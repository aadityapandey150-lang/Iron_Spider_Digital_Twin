import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";


// ======================================================
// IRON SPIDER DIGITAL TWIN
// Three.js + Python WebSocket Telemetry
// ======================================================


// ======================================================
// 1. SCENE
// ======================================================

const scene = new THREE.Scene();

scene.background = new THREE.Color(0x020409);


// ======================================================
// 2. CAMERA
// ======================================================

const camera = new THREE.PerspectiveCamera(
    45,
    window.innerWidth / window.innerHeight,
    0.1,
    1000
);

camera.position.set(
    3,
    1.8,
    5
);


// ======================================================
// 3. RENDERER
// ======================================================

const renderer = new THREE.WebGLRenderer({
    antialias: true,
    alpha: true
});

renderer.setSize(
    window.innerWidth,
    window.innerHeight
);

renderer.setPixelRatio(
    Math.min(window.devicePixelRatio, 2)
);

renderer.outputColorSpace = THREE.SRGBColorSpace;

document.body.appendChild(renderer.domElement);


// ======================================================
// 4. CONTROLS
// ======================================================

const controls = new OrbitControls(
    camera,
    renderer.domElement
);

controls.enableDamping = true;

controls.dampingFactor = 0.05;

controls.enablePan = false;

controls.minDistance = 2;

controls.maxDistance = 10;

controls.target.set(
    0,
    1,
    0
);


// ======================================================
// 5. LIGHTING
// ======================================================

const ambientLight = new THREE.AmbientLight(
    0xffffff,
    1.5
);

scene.add(ambientLight);


const keyLight = new THREE.DirectionalLight(
    0xffffff,
    3
);

keyLight.position.set(
    5,
    8,
    5
);

scene.add(keyLight);


const fillLight = new THREE.DirectionalLight(
    0x6688ff,
    2
);

fillLight.position.set(
    -5,
    3,
    2
);

scene.add(fillLight);


const backLight = new THREE.DirectionalLight(
    0xff2222,
    2
);

backLight.position.set(
    0,
    4,
    -6
);

scene.add(backLight);


// ======================================================
// 6. FLOOR
// ======================================================

const floorGeometry = new THREE.CircleGeometry(
    4,
    64
);

const floorMaterial = new THREE.MeshBasicMaterial({
    color: 0x05080d,
    transparent: true,
    opacity: 0.7
});

const floor = new THREE.Mesh(
    floorGeometry,
    floorMaterial
);

floor.rotation.x = -Math.PI / 2;

floor.position.y = -1.3;

scene.add(floor);


// ======================================================
// 7. LOAD IRON SPIDER MODEL
// ======================================================

const loader = new GLTFLoader();

let suit = null;

loader.load(
    "./models/spider-man_-_hybrid_suit.glb",

    function (gltf) {

        suit = gltf.scene;

        scene.add(suit);

        console.log(
            "🕷️ IRON SPIDER SUIT LOADED"
        );


        // ----------------------------------------------
        // MODEL SCALE
        // ----------------------------------------------

        suit.scale.set(
            1,
            1,
            1
        );


        // ----------------------------------------------
        // MODEL POSITION
        // ----------------------------------------------

        suit.position.set(
            0,
            -1.2,
            0
        );


        // ----------------------------------------------
        // ENABLE SHADOWS
        // ----------------------------------------------

        suit.traverse(function (object) {

            if (object.isMesh) {

                object.castShadow = true;

                object.receiveShadow = true;
            }

        });

    },

    function (progress) {

        if (progress.total > 0) {

            const percent =
                (progress.loaded / progress.total) * 100;

            console.log(
                "Suit loading:",
                Math.round(percent) + "%"
            );
        }

    },

    function (error) {

        console.error(
            "❌ ERROR LOADING IRON SPIDER:",
            error
        );

    }

);


// ======================================================
// 8. TELEMETRY DATA
// ======================================================

const telemetry = {

    battery: 100,

    temperature: 28,

    speed: 0,

    leftArm: 0,

    rightArm: 0,

    webBattery: 100,

    webFluid: 100,

    mode: "IDLE"

};


// ======================================================
// 9. UPDATE TEXT VALUES
// ======================================================

function updateValue(
    id,
    value
) {

    const element =
        document.getElementById(id);

    if (!element) {

        return;
    }

    element.textContent = value;
}


// ======================================================
// 10. UPDATE PROGRESS BARS
// ======================================================

function updateBar(
    id,
    value
) {

    const element =
        document.getElementById(id);

    if (!element) {

        return;
    }

    let percentage = Number(value);

    if (percentage < 0) {

        percentage = 0;
    }

    if (percentage > 100) {

        percentage = 100;
    }

    element.style.width =
        percentage + "%";
}


// ======================================================
// 11. UPDATE HUD
// ======================================================

function updateHUD() {


    // ----------------------------------------------
    // MAIN SUIT DATA
    // ----------------------------------------------

    updateValue(
        "battery",
        telemetry.battery
    );


    updateValue(
        "temperature",
        telemetry.temperature
    );


    updateValue(
        "speed",
        telemetry.speed
    );


    updateValue(
        "leftArm",
        telemetry.leftArm
    );


    updateValue(
        "rightArm",
        telemetry.rightArm
    );


    // ----------------------------------------------
    // WEB SHOOTER
    // ----------------------------------------------

    updateValue(
        "webBattery",
        telemetry.webBattery
    );


    updateValue(
        "webFluid",
        telemetry.webFluid
    );


    // ----------------------------------------------
    // MODE
    // ----------------------------------------------

    updateValue(
        "mode",
        telemetry.mode
    );


    // ----------------------------------------------
    // PROGRESS BARS
    // ----------------------------------------------

    updateBar(
        "batteryBar",
        telemetry.battery
    );


    updateBar(
        "webBatteryBar",
        telemetry.webBattery
    );


    updateBar(
        "webFluidBar",
        telemetry.webFluid
    );


    // ==================================================
    // THERMAL STATUS
    // ==================================================

    const thermalStatus =
        document.getElementById(
            "thermalStatus"
        );


    if (thermalStatus) {

        if (
            telemetry.temperature < 40
        ) {

            thermalStatus.textContent =
                "NORMAL";

        }

        else if (
            telemetry.temperature < 60
        ) {

            thermalStatus.textContent =
                "ELEVATED";

        }

        else {

            thermalStatus.textContent =
                "CRITICAL";

        }

    }

}


// ======================================================
// 12. INITIAL HUD UPDATE
// ======================================================

updateHUD();


// ======================================================
// 13. WEBSOCKET CONNECTION
// ======================================================

console.log(
    "Connecting to Python..."
);


const socket =
    new WebSocket(
        "ws://localhost:8765"
    );


// ======================================================
// 14. WEBSOCKET CONNECTED
// ======================================================

socket.onopen = function () {

    console.log(
        "🕷️ CONNECTED TO IRON SPIDER PYTHON"
    );

};


// ======================================================
// 15. RECEIVE PYTHON TELEMETRY
// ======================================================

socket.onmessage = function (event) {

    try {

        const data =
            JSON.parse(event.data);


        console.log(
            "TELEMETRY:",
            data
        );


        // ------------------------------------------
        // PYTHON → BROWSER
        // ------------------------------------------

        telemetry.battery =
            Math.round(
                Number(data.battery)
            );


        telemetry.temperature =
            Math.round(
                Number(data.temperature)
            );


        telemetry.speed =
            Math.round(
                Number(data.speed)
            );


        telemetry.leftArm =
            Math.round(
                Number(data.left_arm)
            );


        telemetry.rightArm =
            Math.round(
                Number(data.right_arm)
            );


        telemetry.webBattery =
            Math.round(
                Number(
                    data.webshooter_battery
                )
            );


        telemetry.webFluid =
            Math.round(
                Number(
                    data.webshooter_fluid
                )
            );


        if (data.mode) {

            telemetry.mode =
                String(
                    data.mode
                ).toUpperCase();

        }


        // ------------------------------------------
        // UPDATE HUD
        // ------------------------------------------

        updateHUD();

    }

    catch (error) {

        console.error(
            "❌ TELEMETRY ERROR:",
            error
        );

    }

};


// ======================================================
// 16. WEBSOCKET ERROR
// ======================================================

socket.onerror = function (error) {

    console.error(
        "❌ WEBSOCKET ERROR:",
        error
    );

};


// ======================================================
// 17. WEBSOCKET CLOSED
// ======================================================

socket.onclose = function () {

    console.log(
        "🔴 PYTHON CONNECTION CLOSED"
    );

};


// ======================================================
// 18. WINDOW RESIZE
// ======================================================

window.addEventListener(
    "resize",
    function () {

        camera.aspect =
            window.innerWidth /
            window.innerHeight;


        camera.updateProjectionMatrix();


        renderer.setSize(
            window.innerWidth,
            window.innerHeight
        );


        renderer.setPixelRatio(
            Math.min(
                window.devicePixelRatio,
                2
            )
        );

    }
);


// ======================================================
// 19. ANIMATION LOOP
// ======================================================

function animate() {

    requestAnimationFrame(
        animate
    );


    controls.update();


    renderer.render(
        scene,
        camera
    );

}


animate();