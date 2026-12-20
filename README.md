# 🔍 Smart Upload: CSU Lost & Found

**CSC 126 – Computer Vision Midterm Project**  
A full-stack web application for the CSU community to report, browse, and claim lost items, powered by a classical **OpenCV** microservice that automatically detects objects, draws bounding boxes, and generates item descriptions.

---

## ✨ Key Features

* **Automated Item Detection (Smart Upload):** Automatically isolates uploaded items from the background and draws a bounding box around the primary object using OpenCV.
* **Heuristic Description Generator:** Analyzes object aspect ratios and surface textures (via Laplacian variance) to auto-classify items (e.g., *Wallet*, *Phone*, *ID Card*) without requiring manual user descriptions.
* **Item Management & Claiming:** Users can report lost items, view detailed AI analysis modals, and submit ownership claims.
* **Admin Dashboard:** Role-based access control allowing administrators to review statistics, verify claims, and mark items as returned.

---

## 🛠️ Tech Stack

| Layer | Technology |
| :--- | :--- |
| **Frontend** | HTML5, CSS3, Vanilla JavaScript |
| **Backend** | Node.js, Express.js, JWT Authentication |
| **Computer Vision** | Python 3, OpenCV (`cv2`), NumPy |
| **Database** | MySQL (XAMPP / WAMP) |

---

## 🧠 Computer Vision Pipeline (`image_processor.py`)

Instead of heavy deep learning models, this system uses **classical OpenCV techniques** for fast, lightweight backend processing:

1. **Image Operations (Preprocessing):** Converts uploaded images to grayscale (`cv2.cvtColor`), applies Gaussian smoothing (`cv2.GaussianBlur`) to reduce noise, and runs Canny edge detection (`cv2.Canny`).
2. **Image Segmentation:** Dilates edges (`cv2.dilate`) to close texture gaps, extracts the largest external contour (`cv2.findContours`), and renders a bounding box (`cv2.rectangle`).
3. **Image Analysis & Transformation:** Computes the bounding box **Aspect Ratio** (`width / height`) and **Laplacian Variance** (`cv2.Laplacian`) to distinguish smooth screens (phones) from textured surfaces (leather wallets).

---

## 🚀 Local Setup & Installation

### Prerequisites
* [Node.js](https://nodejs.org/) (v16+)
* [Python](https://www.python.org/) (v3.8+)
* [XAMPP](https://www.apachefriends.org/) or any MySQL server

### 1. Clone the Repository
```bash
git clone [https://github.com/vinceriddickmoreno-afk/CSC126-Lost-and-Found.git](https://github.com/vinceriddickmoreno-afk/CSC126-Lost-and-Found.git)
cd CSC126-Lost-and-Found

```

### 2. Database Setup

1. Start **Apache** and **MySQL** in XAMPP.
2. Open phpMyAdmin (`http://localhost/phpmyadmin`) and create a new database named `lostandfound`.
3. Import the `schema.sql` file located in the root directory.
4. *(Optional)* To test admin features, register an account on the site, then change its `role` column from `user` to `admin` in the `users` table.

### 3. Python Computer Vision Setup

From the root project directory, create and activate a virtual environment, then install the OpenCV dependencies:

```bash
# Create virtual environment
python -m venv .venv

# Activate (Windows)
.venv\Scripts\activate

# Activate (macOS/Linux)
source .venv/bin/activate

# Install dependencies
pip install -r backend/python_cv/requirements.txt

```

### 4. Backend Setup (Node.js)

Open a terminal, navigate to the `backend` folder, and install dependencies:

```bash
cd backend
npm install

```

Create a `.env` file inside the `backend/` directory:

```env
PORT=5000
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=
DB_NAME=lostandfound
JWT_SECRET=your_secret_key_here

```

Start the backend server:

```bash
npm run dev

```

*Expected output:* `✅ Secure Backend running on port 5000`

### 5. Frontend Setup

Open a second terminal in the root project directory and serve the frontend:

```bash
npx serve frontend -l 5500

```

Open your browser and navigate to **`http://localhost:5500`**.

---

## ⚠️ Known Limitations

* **Cluttered Backgrounds & Holding Objects:** Because the pipeline relies on geometric contour detection rather than object recognition (e.g., YOLO), holding an item in your hand includes finger edges in the contour—skewing the aspect ratio and texture calculations. Items photographed flat on plain surfaces yield the highest accuracy.
* **Lighting & Shadows:** Harsh shadows or heavily grained surfaces (such as dark wood tables) can trigger false Canny edges.

---

## 🚀 Final Project Upgrade: YOLOv8 Object Detection

For the final project, the classical OpenCV contour/heuristic pipeline in `backend/python_cv/image_processor.py` was replaced with a **custom-trained YOLOv8n** object detection model served via a Flask + CORS microservice (`http://localhost:5001/predict`), using the trained weights at `backend/python_cv/best.pt`. The Node.js backend (`backend/controllers/itemController.js`) now sends uploaded images to the Flask service, saves the annotated bounding-box image, and appends the detected class labels and confidence scores to the item description.

### Dataset
* **Source:** [`wallet-keys-glasses-detection` v1](https://universe.roboflow.com/) (Roboflow Universe)
* **Total Images:** 3,435 (**2,830** train / **404** valid / **201** test)
* **Classes (4):** `bag`, `cell-phone`, `glasses`, `wallet`

### Training
* **Script:** `train.py` (base weights: `yolov8n.pt`)
* **Hyperparameters:** 50 epochs, `640×640` image size (`imgsz=640`), batch size `16`, early stopping `patience=10`
* **Hardware:** Google Colab **L4 GPU** (`device=0`)
* **Training Curves:** [`backend/python_cv/results.svg`](backend/python_cv/results.svg)

### Evaluation Metrics (`best.pt` via `model.val()`)

| Metric | Value |
| :--- | :---: |
| **Precision** | 0.9296 |
| **Recall** | 0.8043 |
| **mAP50** | 0.8573 |
| **mAP50-95** | 0.7513 |

### Bug Fix
* **Fixed `GET /api/claims/mine` returning `404` (now `200 OK`):** Added `getMyClaims` to `backend/controllers/claimController.js` (joining `claims` with `items` on `c.item_id = i.id` for `WHERE c.claimant_id = ?`) and registered `router.get('/mine', auth, getMyClaims)` in `backend/routes/claimRoutes.js`.

### Running Locally

Start each service in its own terminal (with MySQL running in XAMPP):

1. **Flask YOLOv8 Microservice (`:5001`)**
   ```bash
   cd backend/python_cv
   python image_processor.py
   ```
   *(Loads `best.pt` and serves `POST http://localhost:5001/predict` and `GET http://localhost:5001/health`.)*

2. **Node.js / Express Backend (`:5000`)**
   ```bash
   cd backend
   npm install
   npm run dev
   ```

3. **Frontend (`:5500`)**
   ```bash
   npx serve frontend -l 5500
   ```
   Open `http://localhost:5500` in your browser.

---

## 📄 License

Developed for **CSC 126 (Computer Vision)** at Caraga State University.

```

<ElicitationsGroup message="Need anything else for your repository or submission?">
  <Elicitation label="Download this README as a file" query="Generate a downloadable README.md file with this exact content."/>
  <Elicitation label="Generate the 2-4 page documentation DOCX" query="Create a downloadable DOCX file for my 6-point CSC 126 project documentation so I can add screenshots and save as PDF."/>
  <Elicitation label="Check backend/Python code integration" query="Help me review my Node.js and Python OpenCV integration code for any potential bugs before recording."/>
</ElicitationsGroup>

```
