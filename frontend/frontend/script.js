const backend = "http://127.0.0.1:5000";

function sendMessage() {
    const input = document.getElementById("user-input");
    const message = input.value.trim();
    const chatBox = document.getElementById("chat-box");

    if (message === "") return;

    // ---- USER MESSAGE BUBBLE ----
    chatBox.innerHTML += `
        <div class="msg user-msg">
            <b>You:</b><br>${message}
        </div>
    `;

    chatBox.scrollTop = chatBox.scrollHeight;

    fetch(backend + "/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: message })
    })
    .then(res => res.json())
    .then(data => {
        // ---- BOT MESSAGE (LINE BY LINE) ----
        chatBox.innerHTML += `
            <div class="msg bot-msg">
                <b>Bot:</b><br>
                ${data.reply.replace(/\n/g, "<br>")}
            </div>
        `;
        chatBox.scrollTop = chatBox.scrollHeight;
    })
    .catch(err => {
        chatBox.innerHTML += `
            <div class="msg bot-msg">
                ❌ Backend not connected
            </div>
        `;
    });

    input.value = "";
}

function scanPrescription() {
    const imageInput = document.getElementById("imageInput");
    const preview = document.getElementById("previewImage");

    if (!imageInput.files.length) {
        alert("Please choose a prescription image");
        return;
    }

    const imageFile = imageInput.files[0];

    // ✅ SHOW IMAGE PREVIEW
    const reader = new FileReader();
    reader.onload = function () {
        preview.src = reader.result;
        preview.style.display = "block";
    };
    reader.readAsDataURL(imageFile);

    // ✅ SEND IMAGE TO BACKEND FOR OCR
    const formData = new FormData();
    formData.append("image", imageFile);

    fetch("http://127.0.0.1:5000/ocr", {
        method: "POST",
        body: formData
    })
    .then(res => res.json())
    .then(data => {
        if (data.error) {
            document.getElementById("ocrResult").innerText =
                "OCR Error: " + data.error;
        } else {
            document.getElementById("ocrResult").innerHTML =
                "🧾 Extracted Prescription Text:\n\n" +
                data.text.replace(/\n/g, "<br>");
        }
    })
    .catch(err => {
        document.getElementById("ocrResult").innerText =
            "❌ OCR backend not reachable";
        console.error(err);
    });
}
