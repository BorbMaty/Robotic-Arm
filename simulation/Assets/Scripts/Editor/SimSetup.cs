using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using Object = UnityEngine.Object;

/// <summary>Builds the whole scene from the CAD export, so nothing in it is edited by hand.
/// Input: Assets/Models_UR/&lt;Arm|Box|Display&gt;/ (hardware/arm/slim/cad/export_unity.py). See simulation/README.md.</summary>
public static class SimSetup
{
    const string ScenePath = "Assets/Scenes/Sim.unity", Generated = "Assets/Generated";
    const float MmToM = 0.001f;
    const float OpeningMm = 83f;   // hardware/arm/slim/gripper_parallel/README.md
    static readonly float[] StartPose = { 0f, 60f, -90f, -60f, 0f, 0f };   // START_DEG of robotic_arm.ui

    // ---- the export's JSON (arm.json, box.json, display.json)
    [Serializable] class Export { public float obj_unit_mm; public float[] origin_m, bbox_mm, grip_mm; public Joint[] joints; public Part[] parts; public Gripper gripper; }
    [Serializable] class Joint { public string name; public float[] point_mm, axis; }
    [Serializable] class Part { public string path, file, obj, colour; public int after_joint; public bool @internal; public float[] matrix; }

    [Serializable] class Gripper { public float open_deg; public Move[] moves; }
    [Serializable] class Move { public string node; public string[] paths; public float[] pivot_mm, axis, arm_mm; public float ratio; }

    // ---- Logs/fk_poses.json (tools/fk_poses.py): 7 points x 3 per pose, robot base frame
    [Serializable] class Poses { public Pose[] poses; }
    [Serializable] class Pose { public float[] q_deg, points_m; }

    /// <summary>Settings, scene, check and pictures in one go (batch mode).</summary>
    [MenuItem("Potyi/Rebuild scene")]
    public static void Run()
    {
        Settings();
        BuildScene();
        Check();
        Previews();
    }

    static void Settings()
    {
        Directory.CreateDirectory(Generated);
        Directory.CreateDirectory("Assets/Scenes");
        PlayerSettings.colorSpace = ColorSpace.Linear;
        PlayerSettings.insecureHttpOption = InsecureHttpOption.DevelopmentOnly;   // the controller is plain http on this PC only
        // 1 = Input System package only; the old Input Manager is deprecated. Takes effect after an editor restart.
        var player = new SerializedObject(AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/ProjectSettings.asset")[0]);
        player.FindProperty("activeInputHandler").intValue = 1;
        player.ApplyModifiedPropertiesWithoutUndo();
        string path = Generated + "/URP.asset";
        var urp = AssetDatabase.LoadAssetAtPath<UniversalRenderPipelineAsset>(path);
        if (urp == null)
        {
            var renderer = ScriptableObject.CreateInstance<UniversalRendererData>();
            AssetDatabase.CreateAsset(renderer, Generated + "/URP_Renderer.asset");
            urp = UniversalRenderPipelineAsset.Create(renderer);
            AssetDatabase.CreateAsset(urp, path);
        }
        urp.msaaSampleCount = 4;
        urp.shadowDistance = 4f;   // m; the scene is under 2 m wide, so the shadow map stays sharp
        EditorUtility.SetDirty(urp);
        GraphicsSettings.defaultRenderPipeline = urp;
        QualitySettings.renderPipeline = urp;
    }

    static void BuildScene()
    {
        var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        var floor = GameObject.CreatePrimitive(PrimitiveType.Plane);   // 10 x 10 m
        floor.name = "Floor";
        floor.GetComponent<Renderer>().sharedMaterial = Mat("Floor", new Color(0.42f, 0.36f, 0.30f), 0f, 0.2f);

        BuildArm();
        Place("Box", null, null);
        Place("Display", null, null);

        var sun = new GameObject("Sun").AddComponent<Light>();
        sun.type = LightType.Directional;
        sun.intensity = 1.3f;
        sun.shadows = LightShadows.Soft;
        sun.transform.rotation = Quaternion.Euler(50f, 145f, 0f);
        RenderSettings.ambientMode = AmbientMode.Flat;
        RenderSettings.ambientLight = new Color(0.45f, 0.45f, 0.5f);
        var cam = new GameObject("Main Camera") { tag = "MainCamera" }.AddComponent<Camera>();
        cam.nearClipPlane = 0.01f;
        cam.fieldOfView = 36f;
        cam.backgroundColor = new Color(0.75f, 0.78f, 0.82f);
        cam.clearFlags = CameraClearFlags.SolidColor;
        var fit = cam.gameObject.AddComponent<ViewCamera>();
        fit.panel = Object.FindAnyObjectByType<FormulaPanel>();
        fit.arm = Object.FindAnyObjectByType<ArmView>();
        fit.arm.SetAngles(StartPose);   // so the scene looks right before Play too
        fit.still = new[] { "Box", "Display" }.Select(GameObject.Find).Where(go => go != null).Select(go =>
        {
            var all = go.GetComponentsInChildren<Renderer>().Select(x => x.bounds).ToArray();
            return all.Aggregate((a, b) => { a.Encapsulate(b); return a; });
        }).ToArray();
        fit.Fit(cam, 16f / 9f, 0f);
        EditorSceneManager.SaveScene(scene, ScenePath);
        EditorBuildSettings.scenes = new[] { new EditorBuildSettingsScene(ScenePath, true) };
        AssetDatabase.SaveAssets();
    }

    static void BuildArm()
    {
        var export = Load("Arm") ?? throw new FileNotFoundException("Assets/Models_UR/Arm/arm.json: run the CAD export first");
        if (export.joints.Length != 6) throw new InvalidDataException("arm.json: need 6 joints");
        var view = new GameObject("Arm").AddComponent<ArmView>();
        view.joints = new Transform[6];
        view.axes = new Vector3[6];
        Transform parent = view.transform;
        for (int i = 0; i < 6; i++)
        {
            parent = Empty(export.joints[i].name, parent, Point(export, export.joints[i].point_mm));
            view.joints[i] = parent;
            view.axes[i] = V(export.joints[i].axis);
        }
        view.grip = Empty("Grip", parent, Point(export, export.grip_mm));
        Place("Arm", view.transform, view.joints);
        view.movers = export.gripper.moves.Select(m => Mover(export, m, parent)).ToArray();
        view.gameObject.AddComponent<FormulaPanel>().arrows =
            Enumerable.Range(0, 6).Select(i => Arrow(view.joints[i], view.axes[i])).ToArray();
    }

    /// <summary>Pivot for the gripper parts that move together.</summary>
    static ArmView.Mover Mover(Export export, Move move, Transform tool)
    {
        var pivot = Empty(move.node, tool, Point(export, move.pivot_mm));
        foreach (var path in move.paths)
        {
            var part = GameObject.Find(path.Replace('/', '.')) ?? throw new InvalidDataException($"gripper part {path} was not exported");
            part.transform.SetParent(pivot, true);
        }
        return new ArmView.Mover { name = move.node, pivot = pivot, axis = V(move.axis), arm = V(move.arm_mm) * MmToM, rest = pivot.localPosition, ratio = move.ratio };
    }

    /// <summary>Thin rod with a ball at the +a_i end: the axis the panel's formulas use.</summary>
    static GameObject Arrow(Transform joint, Vector3 robotAxis)
    {
        const float half = 0.11f;   // m, sticks out of the widest can
        var arrow = new GameObject("Axis");
        foreach (var (shape, at, scale) in new[] {
            (PrimitiveType.Cylinder, 0f, new Vector3(0.003f, half, 0.003f)),
            (PrimitiveType.Sphere, half, Vector3.one * 0.012f) })
        {
            var go = GameObject.CreatePrimitive(shape);
            Object.DestroyImmediate(go.GetComponent<Collider>());
            go.GetComponent<Renderer>().sharedMaterial = Mat("Axis", new Color(1f, 0.55f, 0f), 0f, 0.3f);
            go.transform.localPosition = Vector3.up * at;
            go.transform.localScale = scale;
            go.transform.SetParent(arrow.transform, false);
        }
        arrow.transform.SetPositionAndRotation(joint.position, Quaternion.FromToRotation(Vector3.up, RobotFrame.ToUnity(robotAxis)));
        arrow.transform.SetParent(joint, true);
        return arrow;
    }

    /// <summary>Puts every part of one export at its CAD place, under the joint that moves it.</summary>
    static void Place(string set, Transform root, Transform[] joints)
    {
        var export = Load(set);
        if (export == null) { Debug.LogWarning($"[Sim] {set}: not exported yet, left out"); return; }
        if (root == null) root = new GameObject(set).transform;
        foreach (var part in export.parts)
        {
            var model = AssetDatabase.LoadAssetAtPath<GameObject>($"Assets/Models_UR/{set}/{part.obj}")
                ?? throw new FileNotFoundException($"{set}/{part.obj} is in the JSON but not on disk");
            // Unity's OBJ importer mirrors X, so vertex v becomes F v. World = M (R v + t) = (M R F) (F v) + M t,
            // with M = RobotFrame.ToUnity. M and F both mirror, so M R F is a plain rotation.
            float[] m = part.matrix;
            Vector3 Col(int c) => RobotFrame.ToUnity(new Vector3(m[c], m[4 + c], m[8 + c]));
            var rot = Quaternion.LookRotation(Col(2), Col(1));
            var go = (GameObject)PrefabUtility.InstantiatePrefab(model);
            go.name = part.path.Replace('/', '.');
            go.transform.SetPositionAndRotation(Point(export, new[] { m[3], m[7], m[11] }), rot);
            go.transform.localScale = Vector3.one * (export.obj_unit_mm * MmToM);
            go.transform.SetParent(part.after_joint == 0 || joints == null ? root : joints[part.after_joint - 1], true);
            foreach (var r in go.GetComponentsInChildren<Renderer>())
                r.sharedMaterials = Enumerable.Repeat(PartMat(part), r.sharedMaterials.Length).ToArray();
        }
        Debug.Log($"[Sim] {set}: {export.parts.Length} parts");
    }

    /// <summary>Potyi's colours: purple covers, white printed parts; bought parts grey.</summary>
    static Material PartMat(Part part)
    {
        bool Has(params string[] words) => string.IsNullOrEmpty(part.colour) && words.Any(w => part.file.IndexOf(w, StringComparison.OrdinalIgnoreCase) >= 0);
        if (part.colour == "metal" || Has("Brg", "Dowel", "Pins.", "Pin4x", "Pin5x", "PlanetPin", "Screw", "Motor_", "Magnet", "AS5600", "Servo", "_D_"))
            return Mat("Metal", new Color(0.55f, 0.56f, 0.58f), 0.6f, 0.5f);
        if (part.colour == "black" || Has("Ribbon", "Belt", "Pad")) return Mat("Black", new Color(0.06f, 0.06f, 0.07f), 0f, 0.3f);
        if (part.colour == "purple" || Has("Can", "Cover", "Hood", "Front", "Lid")) return Mat("Purple", new Color(0.36f, 0.16f, 0.62f), 0f, 0.45f);
        return Mat("White", new Color(0.88f, 0.88f, 0.86f), 0f, 0.4f);
    }

    static Material Mat(string name, Color color, float metallic, float smoothness)
    {
        string path = $"{Generated}/{name}.mat";
        var mat = AssetDatabase.LoadAssetAtPath<Material>(path);
        if (mat == null) AssetDatabase.CreateAsset(mat = new Material(Shader.Find("Universal Render Pipeline/Lit")), path);
        mat.SetColor("_BaseColor", color);
        mat.SetFloat("_Metallic", metallic);
        mat.SetFloat("_Smoothness", smoothness);
        return mat;
    }

    // ---- checks

    /// <summary>Stops with an error if the scene differs from the CAD (size, mirroring) or from the Python kinematics.</summary>
    [MenuItem("Potyi/Check scene")]
    public static void Check()
    {
        EditorSceneManager.OpenScene(ScenePath);
        var view = Object.FindAnyObjectByType<ArmView>();
        view.SetAngles(new float[6]);   // the CAD box is the zero pose, the saved scene is not
        CheckBounds("Arm");
        CheckBounds("Box");
        CheckBounds("Display");

        const string file = "Logs/fk_poses.json";
        if (!File.Exists(file)) throw new FileNotFoundException(file + ": run tools/fk_poses.py first");
        var poses = JsonUtility.FromJson<Poses>(File.ReadAllText(file)).poses;
        var points = new[] { view.joints[1], view.joints[2], view.joints[3], view.joints[4], view.joints[5], view.grip };
        float worst = 0f;
        foreach (var pose in poses)
        {
            view.SetAngles(pose.q_deg);
            for (int i = 0; i < points.Length; i++)
                worst = Mathf.Max(worst, Vector3.Distance(points[i].position, RobotFrame.ToUnity(V(pose.points_m, 3 * i))));
            // The points alone can't see J6 or the roll of the tool: compare where a point 0.1 m to the tool's left goes.
            var side = view.grip.TransformPoint(RobotFrame.ToUnity(new Vector3(0f, 0.1f, 0f)));
            worst = Mathf.Max(worst, Vector3.Distance(side, RobotFrame.ToUnity(V(pose.points_m, 3 * points.Length))));
        }
        view.SetAngles(new float[6]);
        // A wrong hinge, direction or ratio gives another opening than the CAD, or jaws that shift sideways or turn.
        Transform a = view.movers.Single(m => m.name == "JawA").pivot, b = view.movers.Single(m => m.name == "JawB").pivot;
        Vector3 closed = b.position - a.position;
        view.SetGrip(Load("Arm").gripper.open_deg);
        Vector3 shift = b.position - a.position - closed;
        float opening = shift.magnitude * 1000f;
        bool apart = Vector3.Dot(shift, closed) > 0f;
        view.SetGrip(0f);
        Debug.Log($"[Sim] Gripper opens {opening:0.0} mm");
        if (!apart || !(Mathf.Abs(opening - OpeningMm) < 0.5f)) throw new Exception($"[Sim] gripper opening differs from the CAD ({OpeningMm} mm)");
        Debug.Log($"[Sim] FK check: {poses.Length} poses, worst difference {worst * 1000f:0.0000} mm");
        if (poses.Length == 0 || !(worst < 1e-4f)) throw new Exception("[Sim] FK check FAILED: limit 0.1 mm");
    }

    static void CheckBounds(string set)
    {
        var export = Load(set);
        if (export == null) return;
        // From the vertices: Renderer.bounds is too big for turned parts.
        Vector3 min = Vector3.positiveInfinity, max = Vector3.negativeInfinity;
        long triangles = 0;
        foreach (var filter in GameObject.Find(set).GetComponentsInChildren<MeshFilter>())
        {
            if (!AssetDatabase.GetAssetPath(filter.sharedMesh).StartsWith("Assets/Models_UR/")) continue;   // axis arrows
            triangles += filter.sharedMesh.triangles.Length / 3;
            var toWorld = filter.transform.localToWorldMatrix;
            foreach (var v in filter.sharedMesh.vertices)
            {
                var p = toWorld.MultiplyPoint3x4(v);
                min = Vector3.Min(min, p);
                max = Vector3.Max(max, p);
            }
        }
        var a = Point(export, export.bbox_mm);
        var b = Point(export, export.bbox_mm.Skip(3).ToArray());
        float worst = Mathf.Max((Vector3.Min(a, b) - min).magnitude, (Vector3.Max(a, b) - max).magnitude);
        Debug.Log($"[Sim] {set}: {triangles} triangles, box differs from the CAD by {worst * 1000f:0.000} mm, lowest point {min.y * 1000f:0.0} mm");
        if (!(worst < 5e-4f)) throw new Exception($"[Sim] {set}: size or place differs from the CAD (limit 0.5 mm)");
    }

    // ---- pictures

    /// <summary>Pictures of a few poses in Logs/Previews, to look at without opening the editor.</summary>
    [MenuItem("Potyi/Render pictures")]
    public static void Previews()
    {
        EditorSceneManager.OpenScene(ScenePath);
        ShaderUtil.allowAsyncCompilation = false;   // otherwise the first pictures show placeholder shaders
        Directory.CreateDirectory("Logs/Previews");
        var view = Object.FindAnyObjectByType<ArmView>();
        var cam = Camera.main;
        void Shot(string name, Vector3 from, params float[] deg)
        {
            view.SetGrip(name.StartsWith("gripper_open") ? Load("Arm").gripper.open_deg : name == "gripper_half" ? Load("Arm").gripper.open_deg / 2f : 0f);
            view.SetAngles(deg);
            Look(cam, from);
            Render(cam, name, 1400, 1000);
        }
        // The real view, in a wide and a narrow window, with and without the sidebar.
        var fit = cam.GetComponent<ViewCamera>();
        foreach (var (name, w, h, sidebar, pose) in new[] {
            ("view_wide", 1600, 900, 0.36f, StartPose), ("view_narrow", 900, 900, 0.38f, StartPose), ("view_free", 1600, 900, 0f, StartPose),
            ("view_stretched", 1600, 900, 0.36f, new[] { -60f, 20f, 0f, 0f, 0f, 0f }), ("view_up", 1600, 900, 0.36f, new[] { 0f, 90f, 0f, 0f, 0f, 0f }) })
        {
            view.SetAngles(pose);
            fit.Snap();
            fit.Fit(cam, (float)w / h, sidebar);
            var part = cam.rect;
            cam.rect = new Rect(0, 0, 1, 1);
            cam.aspect = w * part.width / h;
            foreach (var point in fit.Points())
            {
                var p = cam.WorldToViewportPoint(point);
                if (p.z <= 0f || p.x < 0f || p.x > 1f || p.y < 0f || p.y > 1f) throw new Exception($"[Sim] {name}: part of the scene is outside the picture");
            }
            Render(cam, name, Mathf.RoundToInt(w * part.width), h);
            cam.ResetAspect();
        }
        Shot("start", new Vector3(0.9f, 0.7f, 1.1f), 0, 60, -90, -60, 0, 0);
        Shot("zero_side", new Vector3(1.6f, 0.3f, 0.1f), 0, 0, 0, 0, 0, 0);
        foreach (var name in new[] { "gripper_closed", "gripper_half", "gripper_open" })
            Shot(name, new Vector3(0.5f, 0.35f, 1.0f), 0, 40, -40, 0, 0, 90);
        view.SetNear("J6", "Box");
        Shot("near_box", new Vector3(0.9f, 0.7f, 1.1f), 60, 20, -90, -20, 0, 0);
        view.SetNear("", "");
        Shot("back", new Vector3(-0.9f, 0.8f, -1.0f), 40, 70, -80, 30, -40, 20);
    }

    static void Render(Camera cam, string name, int width, int height)
    {
        var rt = new RenderTexture(width, height, 24);
        cam.targetTexture = rt;
        cam.Render();
        cam.Render();   // the first batch-mode render can come out grey or black
        RenderTexture.active = rt;
        var tex = new Texture2D(width, height, TextureFormat.RGB24, false);
        tex.ReadPixels(new Rect(0, 0, width, height), 0, 0);
        File.WriteAllBytes($"Logs/Previews/{name}.png", tex.EncodeToPNG());
        cam.targetTexture = null;
        RenderTexture.active = null;
    }

    static void Look(Camera cam, Vector3 from)
    {
        cam.transform.position = from;
        cam.transform.LookAt(new Vector3(0.05f, 0.2f, 0.05f));
    }

    // ---- helpers

    static Export Load(string set)
    {
        string path = $"Assets/Models_UR/{set}/{set.ToLowerInvariant()}.json";
        return File.Exists(path) ? JsonUtility.FromJson<Export>(File.ReadAllText(path)) : null;
    }

    static Vector3 V(float[] a, int from = 0) => new Vector3(a[from], a[from + 1], a[from + 2]);

    /// <summary>A point of the export (mm, its own frame) in the Unity scene (m).</summary>
    static Vector3 Point(Export e, float[] mm) => RobotFrame.ToUnity(V(e.origin_m) + V(mm) * MmToM);

    static Transform Empty(string name, Transform parent, Vector3 position)
    {
        var t = new GameObject(name).transform;
        t.position = position;
        t.SetParent(parent, true);
        return t;
    }
}

/// <summary>Import settings for the CAD meshes: untouched size, no materials (SimSetup sets both).</summary>
class CadImport : AssetPostprocessor
{
    void OnPreprocessModel()
    {
        if (!assetPath.StartsWith("Assets/Models_UR/")) return;
        var importer = (ModelImporter)assetImporter;
        importer.useFileScale = false;
        importer.globalScale = 1f;
        importer.materialImportMode = ModelImporterMaterialImportMode.None;
        importer.isReadable = true;   // SimSetup.CheckBounds reads the vertices
    }
}
