
const video = document.getElementById('video');
const statusText = document.getElementById('status');
let mood = "neutral", detections = null;
const MODELS = '/static/models';

Promise.all([
  faceapi.nets.tinyFaceDetector.loadFromUri(MODELS),
  faceapi.nets.faceExpressionNet.loadFromUri(MODELS)
]).then(startVideo);

function startVideo() {
  navigator.mediaDevices.getUserMedia({ video: true })
    .then(s => video.srcObject = s)
    .catch(e => statusText.innerText = "Camera error!");
}

video.addEventListener('play', () => {
  const canvas = document.getElementById('overlay');
  const size = { width: 640, height: 480 };
  faceapi.matchDimensions(canvas, size);

  setInterval(async () => {
    detections = await faceapi.detectAllFaces(video, new faceapi.TinyFaceDetectorOptions()).withFaceExpressions();
    const resized = faceapi.resizeResults(detections, size);
    const ctx = canvas.getContext('2d'); ctx.clearRect(0,0,640,480);
    faceapi.draw.drawDetections(canvas, resized);
    faceapi.draw.drawFaceExpressions(canvas, resized);
    if (detections.length) {
      let ex = detections[0].expressions;
      mood = Object.keys(ex).reduce((a,b)=> ex[a]>ex[b]?a:b);
      statusText.innerText = "Mood: " + mood;
    } else statusText.innerText = "No face!";
  }, 800);
});

function stopDetection() {
  let s = video.srcObject; if (s) s.getTracks().forEach(t=>t.stop());
  localStorage.setItem("mood", mood);
  localStorage.setItem("expressions", detections?.[0]?.expressions ? JSON.stringify(detections[0].expressions) : '{"neutral":1}');
  window.location.href = "/result";
}