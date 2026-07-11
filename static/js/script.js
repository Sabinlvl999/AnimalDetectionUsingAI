// =============================
// AI Animal Detection System
// =============================

const imageInput = document.getElementById("imageInput");
const preview = document.getElementById("preview");

const loading = document.getElementById("loading");
const resultContent = document.getElementById("resultContent");

const animalName = document.getElementById("animalName");
const confidence = document.getElementById("confidence");
const statusBadge = document.getElementById("statusBadge");
const description = document.getElementById("description");
const detectionsList = document.getElementById("detectionsList");


// =============================
// Choose Image
// =============================

function chooseImage() {
    const input = document.getElementById("imageInput");
    input.click();
}


// =============================
// Preview Image
// =============================

imageInput.addEventListener("change", function () {

    const file = this.files[0];

    if (!file) return;

    preview.src = URL.createObjectURL(file);

});


// =============================
// Upload & Detect
// =============================

async function uploadImage() {

    const file = imageInput.files[0];

    if (!file) {
        alert("Please choose an image first.");
        return;
    }

    const formData = new FormData();
    formData.append("image", file);

    loading.style.display = "block";
    resultContent.style.display = "none";

    try {

        const response = await fetch("/predict", {
            method: "POST",
            body: formData
        });

        const data = await response.json();

        loading.style.display = "none";
        resultContent.style.display = "block";

        if (data.error) {

            animalName.textContent = "Error";
            confidence.textContent = "--";
            statusBadge.textContent = "Failed";
            statusBadge.className = "badge";
            description.textContent = data.error;
            detectionsList.innerHTML = "<li>No detections.</li>";

            return;
        }

        animalName.textContent = data.name;

        confidence.textContent =
            data.confidence_percentage || "0%";

        statusBadge.textContent =
            data.confidence_level || "None";

        statusBadge.className =
            "badge " + (data.confidence_level || "");

        description.textContent =
            data.description;

            // Show detected image with bounding boxes
            if (data.image) {
                preview.src = data.image + "?t=" + new Date().getTime();
            }

            detectionsList.innerHTML = "";

        detectionsList.innerHTML = "";

        if (data.detections.length === 0) {

            detectionsList.innerHTML =
                "<li>No animals detected.</li>";

        }
        else {

            data.detections.forEach(det => {

                const li = document.createElement("li");

                li.innerHTML =
                    `<strong>${det.name}</strong> - ${det.confidence_percentage}`;

                detectionsList.appendChild(li);

            });

        }

    }

    catch (err) {

        loading.style.display = "none";
        resultContent.style.display = "block";

        animalName.textContent = "Server Error";
        confidence.textContent = "--";
        statusBadge.textContent = "Offline";
        statusBadge.className = "badge Low";
        description.textContent =
            "Could not connect to the Flask server.";

        detectionsList.innerHTML =
            "<li>Connection failed.</li>";

    }

}

function checkCamera() {

    fetch("/camera_status")
    .then(response => response.json())
    .then(data => {

        if (data.connected) {

            document.getElementById("liveFeed").style.display = "block";
            document.getElementById("cameraMessage").style.display = "none";

        } else {

            document.getElementById("liveFeed").style.display = "none";
            document.getElementById("cameraMessage").style.display = "block";

        }

    });

}

setInterval(checkCamera, 1000);

checkCamera();
