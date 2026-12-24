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
  hang("Box", nodes.base, at.base);
  for (let i = 1; i <= 6; i++) hang("J" + i, nodes[i > 1 ? "J" + (i - 1) : "base"], at[i > 1 ? "J" + (i - 1) : "base"]);
  // Gripper: links and gears turn with the opening, the jaws only shift (parallel links).
  const moves = head.gripper.moves.map(m => ({ ...m, axis: new THREE.Vector3(...m.axis), arm: new THREE.Vector3(...m.arm_m) }));
  for (const m of moves) { hang(m.node, nodes.J6, at.J6); m.rest = nodes[m.node].position.clone(); m.slides = m.arm.lengthSq() > 0; }
  const turned = new THREE.Quaternion();
  const parts = {}, alarm = new THREE.MeshLambertMaterial({ color: 0xe02424, side: THREE.DoubleSide });
  const materials = Object.fromEntries(Object.entries(COLOURS).map(([k, color]) =>
    [k, new THREE.MeshLambertMaterial({ color, side: THREE.DoubleSide })]));
  for (const m of head.meshes) {
    const g = new THREE.BufferGeometry(), normals = m.offset + m.vertices * 12, index = normals + m.vertices * 4;
    g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(data, m.offset, m.vertices * 3), 3));
    g.setAttribute("normal", new THREE.BufferAttribute(new Int8Array(data, normals, m.vertices * 4), 4, true));
    g.setIndex(new THREE.BufferAttribute(new Uint32Array(data, index, m.indices), 1));
    const mesh = new THREE.Mesh(g, materials[m.colour]);
    mesh.userData.own = mesh.material;
    (parts[m.node] ??= []).push(mesh);
    nodes[m.node].add(mesh);
  }
  const axes = head.axes.map(a => new THREE.Vector3(...a));

  // The bodies of the collision check, drawn over the arm on request.
  const shells = [], ghost = new THREE.MeshBasicMaterial({ color: 0x00a3a3, transparent: true, opacity: 0.22, depthWrite: false });
  const line = new THREE.LineBasicMaterial({ color: 0x007a7a });
  const groupNode = { J0: "base", Display: "base", Forearm: "J3" };   // the others have the name of their node
  const bodies = await fetch("/bodies").then(r => r.json());
  for (const [name, b] of Object.entries(bodies)) {
    const add = (g, position, turn) => {
      const shell = new THREE.Mesh(g, ghost);
      shell.add(new THREE.LineSegments(new THREE.EdgesGeometry(g, 30), line));
      shell.position.copy(position);
      if (turn) shell.quaternion.copy(turn);
      shell.visible = false;
      shells.push(shell);
      nodes[groupNode[name] ?? name].add(shell);
    };
    for (const c of b.cylinders) {
      const from = new THREE.Vector3(...c.slice(0, 3)), axis = new THREE.Vector3(...c.slice(3, 6)).sub(from);
      add(new THREE.CylinderGeometry(c[6], c[6], axis.length(), 32), from.clone().addScaledVector(axis, 0.5),
        new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), axis.clone().normalize()));
    }
    for (const c of b.boxes) {
      const lo = new THREE.Vector3(...c.slice(0, 3)), size = new THREE.Vector3(...c.slice(3)).sub(lo);
      add(new THREE.BoxGeometry(size.x, size.y, size.z), lo.addScaledVector(size, 0.5));
    }
  }
  const toggle = document.getElementById("showBodies");
  toggle.hidden = false;
  toggle.onclick = () => {
    const on = toggle.classList.toggle("on");
    toggle.setAttribute("aria-pressed", on);
    shells.forEach(s => { s.visible = on; });
    ask();
  };

  // Workspace map, from robotic_arm.workspace. Taps go round: off, tool pointing down, any tilt.
  const space = await load("workspace.json").then(r => r.json()).catch(() => null);
  const wanted = space && await fetch("/workspace/hash").then(r => r.json()).catch(() => null);
  if (space && wanted?.config !== space.config) {
    // Made for another arm: say so instead of showing it. New map: uv run python -m robotic_arm.workspace
    Object.assign(document.getElementById("showSpace"), { hidden: false, disabled: true, textContent: "Munkatér: elavult" });
  } else if (space) {
    const button = document.getElementById("showSpace"), off = button.textContent;
    const cloud = (cells, color, opacity, cut) => {
      // One cube per cell, only the skin (a free neighbour): the inside can't be seen anyway.
      const step = space.cell_mm, key = (x, y, z) => `${x},${y},${z}`, all = new Set(), kept = [], skin = [];
      for (let i = 0; i < cells.length; i += 3) if (!cut || cells[i + 1] >= 0) kept.push(cells.slice(i, i + 3));
      for (const c of kept) all.add(key(...c));
      const sides = [[step, 0, 0], [-step, 0, 0], [0, step, 0], [0, -step, 0], [0, 0, step], [0, 0, -step]];
      for (const [x, y, z] of kept) if (sides.some(([a, b, c]) => !all.has(key(x + a, y + b, z + c)))) skin.push([x, y, z]);
      const size = step / 1000, cubes = new THREE.InstancedMesh(new THREE.BoxGeometry(size, size, size),
        new THREE.MeshLambertMaterial({ color, transparent: true, opacity }), skin.length);
      skin.forEach(([x, y, z], i) => cubes.setMatrixAt(i, new THREE.Matrix4().makeTranslation(x / 1000, y / 1000, z / 1000)));
      cubes.visible = false;
      scene.add(cubes);
      return cubes;
    };
    // The big one is cut open along the middle, or it would hide the arm.
    const maps = [["Munkatér: lefelé", cloud(space.down, 0x2aa876, 0.4, false)], ["Bármilyen dőlés (fele)", cloud(space.any, 0xf0a040, 0.4, true)]];
    let shown = -1;
    button.hidden = false;
    button.onclick = () => {
      shown = shown + 1 < maps.length ? shown + 1 : -1;
      maps.forEach(([, cubes], i) => { cubes.visible = i === shown; });
      button.textContent = shown < 0 ? off : maps[shown][0];
      button.classList.toggle("on", shown >= 0);
      ask();
    };
  }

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
      for (const m of moves) {
        turned.setFromAxisAngle(m.axis, m.ratio * now[6] * Math.PI / 180);
        if (m.slides) nodes[m.node].position.copy(m.arm).applyQuaternion(turned).sub(m.arm).add(m.rest);
        else nodes[m.node].quaternion.copy(turned);
      }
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

  let red = "";
  const show = s => {
    if (red !== s.near_a + s.near_b) {
      red = s.near_a + s.near_b;
      const near = [s.near_a, s.near_b].map(n => groupNode[n] ?? n);
      if (near.includes("J6")) near.push(...moves.map(m => m.node));
      for (const [node, meshes] of Object.entries(parts))
        for (const m of meshes) m.material = near.includes(node) ? alarm : m.userData.own;
      ask();
    }
    const next = [...s.angles_deg, s.grip_deg];
    if (goal && next.every((v, i) => v === goal[i])) return;
    goal = next; ask();
  };
  window.arm3d = { show, nodes, THREE };
  hint.textContent = "Húzd: forgatás · két ujj vagy görgő: nagyítás";
}

init().catch(e => { hint.textContent = "Nincs 3D-nézet (" + e.message + ")"; console.error(e); });
