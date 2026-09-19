import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";

const canvas = document.getElementById("suitCanvas");
const loading = document.getElementById("loading");

// Scene
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x05070a);

// Camera
const camera = new THREE.PerspectiveCamera(
    45,
    window.innerWidth / window.innerHeight,
    0.1,
    1000
);

camera.position.set(0, 1.5, 4);

// Renderer
const renderer = new THREE.WebGLRenderer({
    canvas: canvas,
    antialias: true
});

renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));

renderer.outputColorSpace = THREE.SRGBColorSpace;

// Lighting
const ambientLight = new THREE.AmbientLight(0xffffff, 2);
scene.add(ambientLight);

const keyLight = new THREE.DirectionalLight(0xffffff, 3);
keyLight.position.set(3, 5, 5);
scene.add(keyLight);

const rimLight = new THREE.DirectionalLight(0x4477ff, 2);
rimLight.position.set(-4, 3, -4);
scene.add(rimLight);

// Controls
const controls = new OrbitControls(camera, renderer.domElement);

controls.enableDamping = true;
controls.dampingFactor = 0.05;

controls.minDistance = 1;
controls.maxDistance = 10;

controls.target.set(0, 1, 0);

// Load 3D suit
const loader = new GLTFLoader();

loader.load(
    "./models/spider-man_-_hybrid_suit.glb",

    (gltf) => {

        const suit = gltf.scene;

        scene.add(suit);

        // Calculate model size
        const box = new THREE.Box3().setFromObject(suit);
        const size = box.getSize(new THREE.Vector3());
        const center = box.getCenter(new THREE.Vector3());

        // Center the model
        suit.position.x -= center.x;
        suit.position.y -= center.y;
        suit.position.z -= center.z;

        // Scale model automatically
        const maxDimension = Math.max(size.x, size.y, size.z);

        if (maxDimension > 0) {
            const scale = 2.5 / maxDimension;
            suit.scale.setScalar(scale);
        }

        // Move camera target slightly upward
        controls.target.set(0, 0.3, 0);

        loading.style.display = "none";

        console.log("IRON SPIDER SUIT LOADED");
    },

    (progress) => {
        if (progress.total) {
            const percent = Math.round(
                (progress.loaded / progress.total) * 100
            );

            loading.textContent = `LOADING SUIT... ${percent}%`;
        }
    },

    (error) => {
        console.error("MODEL ERROR:", error);

        loading.textContent =
            "ERROR: Could not load Iron Spider model.";
    }
);

// Animation loop
function animate() {

    requestAnimationFrame(animate);

    controls.update();

    renderer.render(scene, camera);
}

animate();

// Responsive
window.addEventListener("resize", () => {

    camera.aspect =
        window.innerWidth / window.innerHeight;

    camera.updateProjectionMatrix();

    renderer.setSize(
        window.innerWidth,
        window.innerHeight
    );

});