const video = document.getElementById('video');
const canvas = document.getElementById('canvas');
const ctx = canvas.getContext('2d');
const countEl = document.getElementById('count');

// Inisialisasi MediaPipe Hands
const hands = new Hands({
  locateFile: (file) => `https://cdn.jsdelivr.net/npm/@mediapipe/hands/${file}`
});

hands.setOptions({
  maxNumHands: 1,
  modelComplexity: 1,
  minDetectionConfidence: 0.7,
  minTrackingConfidence: 0.7
});

// Fungsi yang dijalankan setiap frame kamera terbaca
hands.onResults((results) => {
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  ctx.drawImage(results.image, 0, 0, canvas.width, canvas.height);

  let fingers = 0;

  if (results.multiHandLandmarks && results.multiHandLandmarks.length > 0) {
    const lm = results.multiHandLandmarks[0];
    const isRight = results.multiHandedness[0].label === 'Right';

    // Gambar garis dan titik kerangka tangan
    drawConnectors(ctx, lm, HAND_CONNECTIONS, { color: '#38bdf8', lineWidth: 3 });
    drawLandmarks(ctx, lm, { color: '#ffffff', lineWidth: 1, radius: 4 });

    // Cek Jempol (sumbu X karena canvas di-mirror)
    if ((isRight && lm[4].x < lm[3].x) || (!isRight && lm[4].x > lm[3].x)) {
      fingers++;
    }

    // Cek 4 jari lainnya (sumbu Y)
    const tips = [8, 12, 16, 20];
    tips.forEach((tip) => {
      if (lm[tip].y < lm[tip - 2].y) {
        fingers++;
      }
    });
  }

  countEl.innerText = fingers;
});

// Jalankan webcam
const camera = new Camera(video, {
  onFrame: async () => {
    await hands.send({ image: video });
  },
  width: 800,
  height: 600
});

camera.start();
