// 3D view of the arm: CAD meshes from simulation/tools/web_model.py, turned to the angles of /state.
// Kept apart from ui.html, so the STOP button and the jogging still work if anything here fails.
import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";

const COLOURS = { white: 0xf2f0f4, purple: 0x6a35b5, metal: 0x8d8a99, black: 0x26222e };
const FOLLOW_S = 0.08;   // smooths the ten states a second into continuous motion
const canvas = document.getElementById("arm"), hint = document.getElementById("hint");

async function load(name) {
  const r = await fetch("/web/" + name);
  if (!r.ok) throw new Error(name + " hiányzik: uv run python simulation/tools/web_model.py");
  return r;
}

async function init() {
  const [head, data] = await Promise.all([load("model.json").then(r => r.json()), load("model.bin").then(r => r.arrayBuffer())]);
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(32, 1, 0.05, 10);
  camera.up.set(0, 0, 1);   // the robot's frame: X forward, Y left, Z up, metres
  scene.add(new THREE.HemisphereLight(0xffffff, 0xa79fb5, 1.7));
  const sun = new THREE.DirectionalLight(0xffffff, 1.7);
  sun.position.set(1, 1.5, 2);
  scene.add(sun);

  // Floor: a ring at the full reach and a grid of 10 cm squares.
  const grid = new THREE.GridHelper(1, 10, 0xb39ddb, 0xd9cfee);
  grid.rotation.x = Math.PI / 2;
  const ring = new THREE.Mesh(new THREE.RingGeometry(head.reach_m - 0.002, head.reach_m + 0.002, 96),
    new THREE.MeshBasicMaterial({ color: 0x6a35b5, side: THREE.DoubleSide }));
  ring.position.z = 0.0005;
  scene.add(grid, ring);

  // Chain of joints: each group sits on its joint's axis, inside the one before it.
  const nodes = {}, origin = new THREE.Vector3(...head.origin_m), at = {};
  const hang = (name, parent, parentAt) => {
    nodes[name] = new THREE.Group();
    at[name] = new THREE.Vector3(...(head.pivots_m[name] ?? [0, 0, 0]));
    nodes[name].position.copy(at[name]).sub(parentAt);
    parent.add(nodes[name]);
  };
  hang("base", scene, origin.clone().negate());
  for (let i = 1; i <= 6; i++) hang("J" + i, nodes[i > 1 ? "J" + (i - 1) : "base"], at[i > 1 ? "J" + (i - 1) : "base"]);
  for (const f of ["FingerA", "FingerB"]) hang(f, nodes.J6, at.J6);
  const materials = Object.fromEntries(Object.entries(COLOURS).map(([k, color]) =>
    [k, new THREE.MeshLambertMaterial({ color, side: THREE.DoubleSide })]));
  for (const m of head.meshes) {
    const g = new THREE.BufferGeometry(), normals = m.offset + m.vertices * 12, index = normals + m.vertices * 4;
    g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(data, m.offset, m.vertices * 3), 3));
    g.setAttribute("normal", new THREE.BufferAttribute(new Int8Array(data, normals, m.vertices * 4), 4, true));
    g.setIndex(new THREE.BufferAttribute(new Uint32Array(data, index, m.indices), 1));
    nodes[m.node].add(new THREE.Mesh(g, materials[m.colour]));
  }
  const axes = head.axes.map(a => new THREE.Vector3(...a)), up = new THREE.Vector3(0, 0, 1);

  const controls = new OrbitControls(camera, canvas);
  controls.enablePan = false;
  controls.minDistance = 0.3; controls.maxDistance = 3;
  controls.maxPolarAngle = Math.PI / 2 - 0.03;   // stay above the floor
  controls.target.set(0.06, 0, 0.2);
  camera.position.set(1.02, -0.95, 0.72);
  controls.update();
  controls.saveState();
  document.getElementById("viewReset").onclick = () => controls.reset();

  // Draws only while something changes, so the Pi rests when the arm does.
  let now = null, goal = null, last = 0, waiting = false;
  const ask = () => { if (!waiting) { waiting = true; requestAnimationFrame(frame); } };
  function frame(t) {
    waiting = false;
    const dt = Math.min((t - last) / 1000, 0.1);
    last = t;
    if (goal) {
      now ??= goal.slice();
      let left = 0;
      now = now.map((v, i) => { const d = goal[i] - v; left = Math.max(left, Math.abs(d)); return v + d * (1 - Math.exp(-dt / FOLLOW_S)); });
      if (left > 0.02) ask(); else now = goal.slice();
      axes.forEach((a, i) => nodes["J" + (i + 1)].quaternion.setFromAxisAngle(a, now[i] * Math.PI / 180));
      nodes.FingerA.quaternion.setFromAxisAngle(up, now[6] * Math.PI / 180);
      nodes.FingerB.quaternion.setFromAxisAngle(up, -now[6] * Math.PI / 180);
    }
    renderer.render(scene, camera);
  }
  controls.addEventListener("change", ask);
  new ResizeObserver(() => {
    const w = canvas.clientWidth, h = canvas.clientHeight;
    if (!w || !h) return;
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    ask();
  }).observe(canvas);

  const show = s => {
    const next = [...s.angles_deg, s.grip_deg];
    if (goal && next.every((v, i) => v === goal[i])) return;
    goal = next; ask();
  };
  window.arm3d = { show, nodes, THREE };
  hint.textContent = "Húzd: forgatás · két ujj vagy görgő: nagyítás";
}

init().catch(e => { hint.textContent = "Nincs 3D-nézet (" + e.message + ")"; console.error(e); });
