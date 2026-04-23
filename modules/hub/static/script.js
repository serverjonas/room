let slider = document.getElementById("slider");
let info = document.getElementById("info");

let userControl = false;

// --------------------
// STATE LOOP
// --------------------
async function update() {
    let res = await fetch("/hub/api/state");
    let data = await res.json();

    let brightness = Math.floor(data.pos * 100);

    if (!userControl) {
        slider.value = brightness;
    }

    info.innerText =
        "Position: " + brightness + "% | Dir: " + data.dir;

}

setInterval(update, 200);


// --------------------
// USER SLIDER CONTROL
// --------------------
slider.addEventListener("input", () => {
    userControl = true;
});

slider.addEventListener("change", async () => {
    let value = slider.value / 100;

    await fetch("/hub/api/set_target", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ value })
    });

    userControl = false;
});


// --------------------
// CALIBRATION
// --------------------
async function calibrate() {
    await fetch("/hub/api/calibrate", { method: "POST" });
}