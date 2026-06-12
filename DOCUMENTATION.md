# Dokumentasi Sistem Keamanan ATM dengan OWL-ViT

## Gambaran Umum

Sistem keamanan ATM berbasis `OWL-ViT` (Open-World Localization Vision Transformer) dirancang untuk mendeteksi apakah wajah pengguna terlihat dengan jelas. Transaksi hanya dapat dilanjutkan jika:

1. **Wajah terdeteksi** dengan confidence cukup tinggi
2. **Tidak ada masker** atau penutup wajah yang terdeteksi
3. **Tidak ada kacamata hitam** yang menghalangi mata
4. **Fitur wajah terlihat** dengan jelas (mata, hidung, mulut)

---

## File-file Implementasi

### 1. **`atm_security_owlvit.py`** (BARU - Utama)

File modul utama yang berisi implementasi lengkap sistem keamanan ATM.

#### Kelas: `ATMSecuritySystem`

**Inisialisasi:**
```python
system = ATMSecuritySystem(
    model_name="google/owlvit-base-patch32",
    device=None,  # Auto-detect GPU/CPU
    face_threshold=0.10,           # Ambang deteksi wajah
    occlusion_threshold=0.12,      # Ambang deteksi masker/kacamata
    visible_feature_threshold=0.08 # Ambang deteksi fitur terlihat
)
```

**Methods:**

1. **`detect_face_visibility(image)`**
   - Input: PIL Image
   - Output: Dict berisi:
     - `face_detected`: bool
     - `face_confidence`: float (0-1)
     - `mask_confidence`: float (0-1)
     - `sunglasses_confidence`: float (0-1)
     - `visible_features_confidence`: float (0-1)
     - `decision`: bool (akses diberikan/ditolak)
     - `reason`: str (penjelasan keputusan)
     - `detections`: List[Dict] (deteksi individual)

2. **`check_atm_access(image)`**
   - Input: PIL Image
   - Output: Tuple (bool, str, Dict)
     - bool: akses diberikan
     - str: alasan
     - Dict: hasil detail deteksi

3. **`evaluate_simple_dataset(...)`**
   - Evaluasi akurasi pada dataset simple/
   - Menghitung: Accuracy, TP/TN/FP/FN
   - Output: Summary statistics

4. **`annotate_image(image, detections, save_path)`**
   - Menambahkan bounding box ke gambar
   - Warna merah: masker/kacamata, Hijau: wajah/fitur
   - Simpan hasil ke file jika `save_path` diberikan

---

## Query Groups (Deteksi Multi-Query)

Sistem menggunakan pendekatan **multi-query detection** dengan 4 grup:

| Grup | Tujuan | Queries |
|------|--------|---------|
| `face` | Deteksi ada wajah | `"a human face"`, `"a person's face"`, `"a face"` |
| `mask` | Deteksi masker/penutup | `"a face mask"`, `"a medical mask"`, `"a surgical mask"`, `"mask"`, dll |
| `sunglasses` | Deteksi kacamata hitam | `"sunglasses"`, `"dark glasses"`, `"a person wearing sunglasses"` |
| `facial_features` | Deteksi fitur terlihat | `"eyes"`, `"nose"`, `"mouth"` |

---

## Logika Keputusan

```
Wajah terdeteksi?
├─ TIDAK → AKSES DITOLAK: "Wajah tidak terdeteksi"
├─ YA:
   │  Masker/Kacamata terdeteksi?
   │  ├─ YA → AKSES DITOLAK: "Wajah tertutup masker atau kacamata hitam"
   │  ├─ TIDAK:
   │     Fitur wajah (mata/hidung/mulut) terlihat cukup?
   │     ├─ TIDAK → AKSES DITOLAK: "Fitur wajah tidak cukup terlihat"
   │     ├─ YA → AKSES DIBERIKAN: "Wajah terlihat dengan jelas"
```

---

## Penggunaan

### Mode 1: Periksa Gambar Individual

```bash
cd /home/kanz/Documents/softProjects/Python/deepL/ATM_Secure

# Periksa gambar
python atm_security_owlvit.py --image /path/to/image.jpg

# Periksa dan simpan gambar beranotasi
python atm_security_owlvit.py --image /path/to/image.jpg --annotated output.jpg
```

### Mode 2: Evaluasi Dataset Simple

```bash
# Evaluasi dengan 25 sampel masked + 25 sampel unmasked (default)
python atm_security_owlvit.py --evaluate

# Evaluasi dengan sampel lebih besar
python atm_security_owlvit.py --evaluate --masked-sample 50 --unmasked-sample 50
```

### Mode 3: Sesuaikan Threshold

```bash
# Ubah ambang deteksi lebih sensitif
python atm_security_owlvit.py \
  --image photo.jpg \
  --face-threshold 0.08 \
  --occlusion-threshold 0.10 \
  --feature-threshold 0.07
```

### Mode 4: Gunakan di Python Code

```python
from atm_security_owlvit import ATMSecuritySystem
from PIL import Image

system = ATMSecuritySystem()
image = Image.open("person.jpg")

# Periksa akses
allowed, reason, details = system.check_atm_access(image)
print(f"Akses: {'DIBERIKAN' if allowed else 'DITOLAK'}")
print(f"Alasan: {reason}")

# Dapatkan detail lengkap
result = system.detect_face_visibility(image)
print(f"Face confidence: {result['face_confidence']}")
print(f"Mask confidence: {result['mask_confidence']}")
```

---

## Threshold Tuning

Berdasarkan evaluasi pada dataset simple/, default thresholds:
- `face_threshold = 0.10`: Deteksi minimal wajah harus 10% confidence
- `occlusion_threshold = 0.12`: Masker/kacamata minimal 12% untuk ditolak
- `visible_feature_threshold = 0.08`: Fitur wajah minimal 8% terlihat

**Untuk meningkatkan keamanan (lebih sensitif):**
```
Turunkan face_threshold ke 0.08
Turunkan occlusion_threshold ke 0.10
Turunkan feature_threshold ke 0.06
```

**Untuk lebih permissive:**
```
Naikan face_threshold ke 0.12
Naikan occlusion_threshold ke 0.15
Naikan feature_threshold ke 0.10
```

---

## Output Evaluasi Dataset

Contoh output `--evaluate`:

```
Total gambar: 50
Akurasi: 0.9200
Confusion matrix:
  TP (masked denied): 23
  TN (unmasked allowed): 23
  FP (unmasked denied): 1
  FN (masked allowed): 2
```

---

## Hardware Requirements

- **GPU** (Optional): NVIDIA GPU dengan CUDA untuk inferensi lebih cepat (~0.2s per gambar)
- **CPU** (Default): Intel i5+ dapat menjalankan ~0.3-0.5s per gambar
- **Memory**: ~6GB RAM
- **Storage**: ~500MB untuk model OWL-ViT cache

---

## Troubleshooting

**1. Error "Module not found: transformers"**
```bash
pip install transformers torch pillow
```

**2. Gambar tidak terdeteksi sama sekali (semua ditolak)**
- Coba turunkan `face_threshold` ke 0.05
- Periksa apakah gambar berkualitas baik, pencahayaan memadai

**3. Terlalu banyak false positive (unmasked ditolak)**
- Turunkan `feature_threshold` ke 0.05
- Naikkan `occlusion_threshold` ke 0.15

**4. CUDA out of memory**
- Gunakan CPU: `CUDA_VISIBLE_DEVICES="" python atm_security_owlvit.py ...`
- Atau batch proses gambar lebih kecil

---

## File-file Pendukung (Existing)

| File | Deskripsi |
|------|-----------|
| `scratch_test_owlvit.py` | Test awal OWL-ViT, 4 gambar sample |
| `analyze_scores.py` | Analisis distribusi scores masked vs unmasked |
| `tune_parameters.py` | Grid search untuk optimal threshold |
| `test_facial_parts.py` | Test deteksi parts (mata, hidung, mulut) |
| `test_contrastive.py` | Test contrastive scoring |
| `check_raw_scores.py` | Inspeksi raw output scores |

---

## Next Steps

1. ✅ Implementasi sistem keamanan utama (`atm_security_owlvit.py`)
2. Test dengan berbagai tipe masker (surgical, N95, cloth, kacamata)
3. Optimasi threshold berdasarkan feedback dari lapangan
4. Integrasi dengan sistem ATM real-time (webcam input)
5. Logging dan audit trail untuk setiap transaksi ditolak
6. Dashboard monitoring untuk admin ATM
