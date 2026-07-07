// 웹캠 실행

const video = document.getElementById("video");
const canvas = document.getElementById("canvas");
const cameraBtn = document.getElementById("cameraBtn");

// 카메라 권한 요청
navigator.mediaDevices.getUserMedia({
    video: true
})
.then(stream => {
    video.srcObject = stream;
})
.catch(err => {
    alert("카메라를 사용할 수 없습니다.");
    console.log(err);
});

// 촬영 버튼

cameraBtn.addEventListener("click", function () {

    const context = canvas.getContext("2d");

    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;

    // 현재 화면을 캔버스에 그림
    context.drawImage(video, 0, 0);

    // Base64 이미지
    const image = canvas.toDataURL("image/png");
    // 업로드 이미지 숨기기
    const uploadImage = document.getElementById("uploadImage");

    if (uploadImage) {
        uploadImage.style.display = "none";
    }

    // 촬영 이미지 표시
    const cameraImage = document.getElementById("cameraImage");
    cameraImage.src = image;
    cameraImage.style.display = "block";

    // Flask로 전송
    fetch("/camera_predict", {

        method: "POST",

        headers: {
            "Content-Type": "application/json"
        },

        body: JSON.stringify({
            image: image
        })

    })

    .then(response => response.json())

    .then(data => {

        // 결과 출력
        document.getElementById("result").innerHTML =
            data.result;

        document.getElementById("confidence").innerHTML =
            data.confidence.toFixed(2) + "%";

        // 확률 표시
        let html = "";

        for (const key in data.probabilities) {

            const value = data.probabilities[key];

            html += `
                <div class="mb-3">

                    <b>${key}</b>

                    <div class="progress">

                        <div class="progress-bar"

                            role="progressbar"

                            style="width:${value}%">

                            ${value}%

                        </div>

                    </div>

                </div>
            `;
        }

        document.getElementById("probabilities").innerHTML = html;

    })

    .catch(error => {

        console.log(error);

        alert("예측 실패");

    });

});