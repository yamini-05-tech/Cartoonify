# 🎨 Cartoonify – AI Image Cartoonification App

Cartoonify is a Streamlit-based web application that transforms normal photos into cartoon, anime, sketch, and artistic styles using image processing and AI-based filters.

---

## 🚀 Features

- 📤 Upload images (JPG / PNG)
- 🎭 Apply multiple filters:
  - Cartoon Effect
  - Anime Style
  - Pencil Sketch
  - Ghibli Style
  - Oil Painting
  - Sepia / Vintage
  - Grayscale & more
- 👤 User authentication & profile page
- 🖼️ Save original & processed images in database
- 💳 Payment-based image download
- 🗄️ MySQL database integration
- 🌐 Interactive UI using Streamlit

---

## 🛠️ Tech Stack

### Frontend
- Streamlit
- Streamlit Lottie (animations)

### Backend & Processing
- Python
- OpenCV
- NumPy
- Pillow (PIL)
- Scikit-image
- ONNX Runtime (for AI models)

### Database & Security
- MySQL
- mysql-connector-python
- bcrypt

### Other Libraries
- Requests
- Pyrebase4 (Firebase integration)

---

requirements.txt
streamlit==1.51.0
streamlit-lottie==0.0.5
mysql-connector-python==9.5.0
numpy==2.3.1
pillow==11.3.0
scikit-image
requests==2.32.4
pyrebase4
bcrypt
onnxruntime
opencv-python

▶️ How to Run the Project

1️⃣ Clone the repository

git clone https://github.com/yamini-05-tech/Cartoonify.git
cd Cartoonify


2️⃣ Install dependencies

pip install -r requirements.txt


3️⃣ Configure Database

Create a MySQL database

Update database credentials in database.py

4️⃣ Run the app

streamlit run app.py

👩‍💻 Author

Yamini Sonawane
GitHub: https://github.com/yamini-05-tech
---


