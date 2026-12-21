import streamlit as st
import tensorflow as tf
from PIL import Image
import numpy as np
import os
import joblib

# 1. Cấu hình trang với giao diện Premium
st.set_page_config(
    page_title="AI Chest X-ray Diagnostic Multi-Model",
    page_icon="🏥",
    layout="centered"
)

# Custom CSS cho phong cách hiện đại
st.markdown("""
<style>
    .main {
        background-color: #f0f2f6;
    }
    .stApp {
        max-width: 800px;
        margin: 0 auto;
    }
    .result-container {
        padding: 30px;
        border-radius: 20px;
        text-align: center;
        margin: 20px 0;
        box-shadow: 0 10px 25px rgba(0,0,0,0.1);
        animation: fadeIn 0.8s;
    }
    .normal-res {
        background: linear-gradient(135deg, #d4fc79 0%, #96e6a1 100%);
        color: #1a5c2a;
    }
    .pneumonia-res {
        background: linear-gradient(135deg, #f83600 0%, #f9d423 100%);
        color: #ffffff;
    }
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(20px); }
        to { opacity: 1; transform: translateY(0); }
    }
    .stButton>button {
        background-color: #007bff;
        color: white;
        border-radius: 30px;
        padding: 10px 30px;
        font-weight: 600;
        transition: all 0.3s ease;
        width: 100%;
    }
    .stButton>button:hover {
        transform: scale(1.02);
        box-shadow: 0 5px 15px rgba(0,123,255,0.4);
    }
    .sidebar-text {
        font-size: 0.9rem;
        color: #666;
    }
</style>
""", unsafe_allow_html=True)

# 2. Sidebar - Lựa chọn Mô hình
st.sidebar.title("⚙️ Cấu hình")
model_choice = st.sidebar.selectbox(
    "Chọn mô hình dự đoán:",
    ["ResNet50 (Deep Learning)", "Logistic Regression", "Support Vector Machine (SVM)"]
)

st.sidebar.markdown("---")
st.sidebar.markdown("""
<div class="sidebar-text">
    <b>Hướng dẫn:</b><br>
    1. Chọn mô hình AI mong muốn.<br>
    2. Tải ảnh X-quang lên.<br>
    3. Nhấn nút "Chẩn đoán".
</div>
""", unsafe_allow_html=True)

# 3. Tiêu đề ứng dụng
st.title("🏥 Hệ thống Chẩn đoán Viêm phổi")
st.write(f"Đang sử dụng mô hình: **{model_choice}**")
st.markdown("---")

# 4. Load mô hình (Cache để tối ưu hiệu năng)
@st.cache_resource
def load_selected_model(choice):
    try:
        if choice == "ResNet50 (Deep Learning)":
            model_path = 'best_model.h5'
            if os.path.exists(model_path):
                return tf.keras.models.load_model(model_path), "keras"
        elif choice == "Logistic Regression":
            model_path = 'log_model.joblib'
            if os.path.exists(model_path):
                return joblib.load(model_path), "joblib"
        elif choice == "Support Vector Machine (SVM)":
            model_path = 'svm_model.joblib'
            if os.path.exists(model_path):
                return joblib.load(model_path), "joblib"
    except Exception as e:
        st.error(f"Lỗi khi tải mô hình: {e}")
    return None, None

model, model_type = load_selected_model(model_choice)

if model is None:
    st.warning(f"⚠️ Không tìm thấy file mô hình cho **{model_choice}**. Vui lòng kiểm tra lại thư mục hoặc huấn luyện mô hình trong Notebook.")
else:
    # 5. Widget tải ảnh
    uploaded_file = st.file_uploader("📂 Tải ảnh X-quang lên...", type=["jpg", "jpeg", "png"])

    if uploaded_file is not None:
        image = Image.open(uploaded_file)
        
        col1, col2 = st.columns([1, 1])
        with col1:
            st.image(image, caption="Ảnh của bạn", use_column_width=True)
        
        with col2:
            st.write("🔍 **Thông số hình ảnh:**")
            st.write(f"- Định dạng: `{image.format}`")
            st.write(f"- Kích thước: `{image.size[0]}x{image.size[1]}`")
            
            if st.button('🚀 Bắt đầu Chẩn đoán'):
                with st.spinner(f'Đang phân tích bằng {model_choice}...'):
                    # Tiền xử lý ảnh
                    img_size = 227 # Phải khớp với lúc huấn luyện
                    img = image.convert('RGB')
                    img = img.resize((img_size, img_size))
                    img_array = np.array(img).astype('float32') / 255.0
                    
                    is_pneumonia = False
                    confidence = 0.0

                    # KIỂM TRA TRỰC TIẾP LOẠI MÔ HÌNH ĐỂ TRÁNH LỖI SHAPE
                    if isinstance(model, tf.keras.Model):
                        # Nếu là Keras/ResNet: Cần 4D (1, 227, 227, 3)
                        input_tensor = np.expand_dims(img_array, axis=0)
                        prediction = model.predict(input_tensor)
                        confidence = float(prediction[0][0])
                        is_pneumonia = confidence > 0.5
                    else:
                        # Nếu là Sklearn (LogReg, SVM): Cần 2D (1, 154587)
                        input_flat = img_array.reshape(1, -1)
                        prediction = model.predict(input_flat)
                        
                        # Chuyển đổi kết quả về bool (Sklearn thường trả về mảng [0] hoặc [1])
                        is_pneumonia = bool(prediction[0])
                        
                        # Lấy xác suất nếu có
                        if hasattr(model, "predict_proba"):
                            probs = model.predict_proba(input_flat)
                            confidence = float(probs[0][1])
                        else:
                            confidence = 1.0 if is_pneumonia else 0.0
                    
                    # 6. Hiển thị kết quả
                    if is_pneumonia:
                        st.markdown(f"""
                        <div class="result-container pneumonia-res">
                            <h2 style='margin-bottom:0;'>KẾT QUẢ: VIÊM PHỔI</h2>
                            <p style='font-size: 1.2rem; opacity: 0.9;'>Độ tin cậy: {confidence*100:.2f}%</p>
                        </div>
                        """, unsafe_allow_html=True)
                        st.error("**Cảnh báo:** Các dấu hiệu viêm phổi được phát hiện. Vui lòng tham vấn ý kiến chuyên gia y tế.")
                    else:
                        display_conf = (1 - confidence) if confidence > 0 else 1.0
                        if model_type == "joblib" and not hasattr(model, "predict_proba"):
                            display_conf = 1.0

                        st.markdown(f"""
                        <div class="result-container normal-res">
                            <h2 style='margin-bottom:0;'>KẾT QUẢ: BÌNH THƯỜNG</h2>
                            <p style='font-size: 1.2rem; opacity: 0.9;'>Độ tin cậy: {display_conf*100:.2f}%</p>
                        </div>
                        """, unsafe_allow_html=True)
                        st.success("**Thông báo:** Không phát hiện dấu hiệu bất thường rõ rệt.")

# Footer
st.markdown("---")
st.caption("Kết quả chỉ mang tính chất tham khảo y khoa.")
