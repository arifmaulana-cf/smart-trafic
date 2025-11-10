import sagemaker
from sagemaker.pytorch.model import PyTorchModel
from sagemaker import get_execution_role

# --- 1. Konfigurasi Awal (GANTI INI) ---

# Ganti dengan ARN Role yang Anda siapkan (yang punya izin S3 & SageMaker)
role_arn = "arn:aws:iam::216158042867:role/SageMakerExecutionRole"

# Ganti dengan Image URI PyTorch bawaan AWS yang Anda pilih
# Contoh (gunakan yang sesuai region & versi Anda, misal PyTorch 2.x, GPU):
image_uri = "763104351884.dkr.ecr.us-east-1.amazonaws.com/pytorch-inference:2.1.0-gpu-py310"

# Ganti dengan nama file .tar.gz lokal Anda
local_model_package = "model.tar.gz"

# --- 2. Upload Paket Model ke S3 ---
sess = sagemaker.Session()
s3_bucket = sess.default_bucket()  # Menggunakan bucket S3 default
s3_prefix = "yolov8-onnx-deploy"

print(f"Mengupload {local_model_package} ke s3://{s3_bucket}/{s3_prefix}...")
model_s3_path = sess.upload_data(path=local_model_package, key_prefix=s3_prefix)
print(f"Upload selesai. Path S3: {model_s3_path}")


# --- 3. Tentukan Model SageMaker Anda ---
# Kita gunakan PyTorchModel karena kita memakai container PyTorch
sagemaker_model = PyTorchModel(
    model_data=model_s3_path,    # Path ke model.tar.gz Anda di S3
    role=role_arn,               # Role IAM
    image_uri=image_uri,         # Container bawaan AWS
    entry_point="inference.py",  # Nama skrip inferensi Anda
    sagemaker_session=sess
)


# --- 4. Deploy Model ke Endpoint ---
print("Memulai proses deploy endpoint (ini bisa memakan waktu 5-10 menit)...")

# Pilih tipe instance. Untuk YOLO, Anda perlu GPU, misal 'ml.g4dn.xlarge'
instance_type = "ml.g4dn.xlarge" 
endpoint_name = "yolov8-onnx-endpoint" # Nama unik untuk endpoint Anda

predictor = sagemaker_model.deploy(
    initial_instance_count=1,
    instance_type=instance_type,
    endpoint_name=endpoint_name
)

print(f"\n✅ Berhasil! Endpoint Anda '{predictor.endpoint_name}' sekarang aktif.")
print(f"Anda bisa memanggilnya di: {predictor.endpoint}")