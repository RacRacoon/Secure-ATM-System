# ATM Security System — Face Visibility Detection with OWL-ViT

## Deskripsi
Membangun sistem keamanan ATM yang menggunakan **OWL-ViT** (Open-World Localization Vision Transformer) untuk mendeteksi apakah wajah pengguna ATM terlihat sepenuhnya. Transaksi **hanya diizinkan** jika wajah terdeteksi secara penuh (tanpa masker/penutup wajah).

## Analisis Dataset

Berdasarkan eksplorasi, dataset terdiri dari:

| Folder | Jumlah | Deskripsi |
|--------|--------|-----------|
| `simple/` (index ~1-1805, 3902-4000) | ~1900 gambar | Wajah **dengan masker** (surgical mask, N95, cloth mask) — file kecil, cropped face |
| `simple/` (index ~1806-3901) | ~2100 gambar | Wajah **tanpa masker** (full visible face) — file besar ~250-400KB |
| `Human Faces Dataset/Real Images/` | 5000 gambar | Wajah **tanpa masker** (clean, fully visible) |
| `Human Faces Dataset/AI-Generated Images/` | 4630 gambar | Wajah **tanpa masker** (AI-generated, clean) |

## Pendekatan: OWL-ViT Zero-Shot Detection

OWL-ViT adalah model open-vocabulary object detection dari Google. Model ini bekerja berdasarkan **text-guided detection** — kita memberikan text queries dan model mendeteksi objek yang sesuai di gambar.

### Strategi Deteksi

Untuk sistem keamanan ATM, kita menggunakan OWL-ViT dengan pendekatan **multi-query detection**:

1. **Deteksi wajah**: Query `"a human face"`, `"a person's face"` → Pastikan ada wajah terdeteksi
2. **Deteksi masker/penutup**: Query `"a face mask"`, `"a surgical mask"`, `"a person wearing a mask"` → Cek apakah ada penutup wajah
3. **Logika Keputusan**:
   - ✅ **AKSES DIBERIKAN**: Wajah terdeteksi DAN tidak ada masker/penutup
   - ❌ **AKSES DITOLAK**: Wajah tidak terdeteksi ATAU ada masker/penutup terdeteksi

### Arsitektur Program

```mermaid
flowchart TD
    A[Input Gambar ATM] --> B[OWL-ViT Model]
    B --> C{Deteksi Wajah?}
    C -->|Tidak| D[❌ AKSES DITOLAK\nWajah Tidak Terdeteksi]
    C -->|Ya| E{Deteksi Masker?}
    E -->|Ya| F[❌ AKSES DITOLAK\nWajah Tertutup Masker]
    E -->|Tidak| G[✅ AKSES DIBERIKAN\nWajah Terlihat Penuh]
```

## Proposed Changes

### [NEW] [atm_security_owlvit.py](file:///home/kanz/Documents/softProjects/Python/deepL/ATM_Secure/atm_security_owlvit.py)

Satu file Python utama yang berisi:

1. **`ATMSecuritySystem` class**:
   - Load model OWL-ViT dari HuggingFace (`google/owlvit-base-patch32`)
   - Method `detect_face_visibility(image)` → mendeteksi wajah & masker
   - Method `check_atm_access(image)` → keputusan akses berdasarkan deteksi
   - Confidence threshold tuneable

2. **Pipeline Evaluasi Dataset**:
   - Evaluasi pada sampel dari `simple/` dataset (masked + unmasked)
   - Evaluasi pada sampel dari `Human Faces Dataset/`
   - Menghitung metrik: Accuracy, Precision, Recall, F1-Score
   - Confusion Matrix visualization

3. **Simulasi ATM Transaction**:
   - Simulasi interaktif yang menampilkan gambar + hasil deteksi
   - Menampilkan bounding box deteksi pada gambar
   - Status akses (GRANTED / DENIED) dengan alasan

4. **Visualisasi Hasil**:
   - Grid gambar dengan bounding box dan status akses
   - Confusion matrix
   - Distribution chart confidence scores
   - Summary statistics

> [!IMPORTANT]
> Model OWL-ViT memerlukan library `transformers` dan `torch`. Program akan menggunakan CPU/GPU yang tersedia.

## Open Questions

> [!IMPORTANT]
> 1. Apakah kamu ingin program ini juga bisa menerima **input dari webcam/real-time** selain dari dataset?
> 2. Apakah perlu threshold confidence yang bisa diatur (configurable), atau cukup menggunakan default yang sudah di-tune?
> 3. Apakah output visualisasi perlu disimpan ke file gambar, atau cukup ditampilkan di layar (matplotlib)?

## Verification Plan

### Automated Tests
- Jalankan evaluasi pada seluruh `simple/` dataset 
- Hitung akurasi klasifikasi (masked vs unmasked)
- Bandingkan dengan ground truth berdasarkan file index range

### Visual Verification
- Tampilkan sample gambar dengan bounding box deteksi
- Verifikasi bahwa deteksi masker akurat secara visual
