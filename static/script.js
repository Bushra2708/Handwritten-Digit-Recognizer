const canvas = document.getElementById("canvas");

const ctx = canvas.getContext("2d");

let drawing = false;


// Background
ctx.fillStyle = "black";

ctx.fillRect(
    0,
    0,
    canvas.width,
    canvas.height
);


// Brush
ctx.strokeStyle = "white";

ctx.lineWidth = 20;

ctx.lineCap = "round";


// Mouse Drawing
canvas.addEventListener("mousedown", () => {
    drawing = true;
});

canvas.addEventListener("mouseup", () => {

    drawing = false;

    ctx.beginPath();
});

canvas.addEventListener("mousemove", draw);


// Touch Drawing
canvas.addEventListener("touchstart", (e) => {

    e.preventDefault();

    drawing = true;
});

canvas.addEventListener("touchend", () => {

    drawing = false;

    ctx.beginPath();
});

canvas.addEventListener("touchmove", touchDraw);


function draw(event){

    if(!drawing) return;

    const rect = canvas.getBoundingClientRect();

    ctx.lineTo(
        event.clientX - rect.left,
        event.clientY - rect.top
    );

    ctx.stroke();

    ctx.beginPath();

    ctx.moveTo(
        event.clientX - rect.left,
        event.clientY - rect.top
    );
}


function touchDraw(event){

    if(!drawing) return;

    const rect = canvas.getBoundingClientRect();

    const touch = event.touches[0];

    ctx.lineTo(
        touch.clientX - rect.left,
        touch.clientY - rect.top
    );

    ctx.stroke();

    ctx.beginPath();

    ctx.moveTo(
        touch.clientX - rect.left,
        touch.clientY - rect.top
    );
}


function clearCanvas(){

    ctx.fillStyle = "black";

    ctx.fillRect(
        0,
        0,
        canvas.width,
        canvas.height
    );

    document.getElementById("result").innerHTML = "";
}


async function predictDigit(){

    const loading =
        document.getElementById("loading");

    loading.classList.add("active");

    const image =
        canvas.toDataURL("image/png");

    const response = await fetch(
        "/predict",
        {
            method:"POST",

            headers:{
                "Content-Type":"application/json"
            },

            body:JSON.stringify({
                image:image
            })
        }
    );

    const data = await response.json();

    loading.classList.remove("active");

    document.getElementById("result").innerHTML =
        `Prediction: ${data.digit}`;

    document
        .getElementById("predict-sound")
        .play();
}


// Cursor Glow
const glow =
    document.querySelector(".cursor-glow");

document.addEventListener(
    "mousemove",
    (e) => {

        glow.style.left = e.clientX + "px";

        glow.style.top = e.clientY + "px";
    }
);


// Particle Generation
const particles =
    document.getElementById("particles");

for(let i=0; i<40; i++){

    const particle =
        document.createElement("div");

    particle.classList.add("particle");

    particle.style.left =
        Math.random() * 100 + "vw";

    particle.style.animationDuration =
        (5 + Math.random()*10) + "s";

    particle.style.opacity =
        Math.random();

    particles.appendChild(particle);
}


// Theme Toggle
function toggleTheme(){

    const body = document.body;

    if(body.classList.contains("dark")){

        body.classList.remove("dark");

        body.classList.add("light");
    }

    else{

        body.classList.remove("light");

        body.classList.add("dark");
    }
}