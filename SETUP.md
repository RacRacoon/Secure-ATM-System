# Setup Guide — ATM Security System

## 📋 Prerequisites

- Python 3.8+
- Virtual environment (aes-env sudah tersedia)
- ~6GB RAM (CPU) atau GPU dengan 4GB VRAM
- ~500MB disk space untuk model cache

---

## ⚙️ Installation Steps

### Step 1: Activate Virtual Environment

```bash
cd /home/kanz/Documents/softProjects/Python/deepL/ATM_Secure

# Activate venv
source ../aes-env/bin/activate

# Verify
python --version  # Should be 3.10+
```

### Step 2: Install Required Dependencies

```bash
# Install core dependencies
pip install transformers torch pillow numpy

# Verify installation
python -c "import torch; print(f'PyTorch {torch.__version__}')"
python -c "import transformers; print(f'Transformers {transformers.__version__}')"
```

### Step 3: Verify Dataset

```bash
# Check if dataset exists
ls -la datasets/simple | head -20
ls -la datasets/Human\ Faces\ Dataset/

# Count images
find datasets/simple -name "*.jpg" | wc -l
# Should show: ~3900 images
```

### Step 4: Test Installation

```bash
# Quick test
python atm_security_owlvit.py --help

# Should output usage information
# Expected output:
# usage: atm_security_owlvit.py [-h] [--image IMAGE] [--annotated ANNOTATED]
#                                [--evaluate] [--masked-sample MASKED_SAMPLE]
#                                [--unmasked-sample UNMASKED_SAMPLE]
#                                [--face-threshold FACE_THRESHOLD]
#                                [--occlusion-threshold OCCLUSION_THRESHOLD]
#                                [--feature-threshold FEATURE_THRESHOLD]
```

---

## 🚀 Quick Verification

### Verify GPU Availability (Optional)

```bash
python -c "import torch; print('GPU available:', torch.cuda.is_available())"
```

### Run First Image Check

```bash
# If you have a test image
python atm_security_owlvit.py --image datasets/simple/simple1806.jpg

# Expected output:
# Initializing ATM Security System...
# Loading OWL-ViT model on cpu/cuda:0...
# --- ATM ACCESS RESULT ---
# Akses: DIBERIKAN
# Alasan: Wajah terlihat dengan jelas, transaksi dapat dilanjutkan.
```

### Run Quick Evaluation

```bash
# Test with 10 samples (fast, ~1 minute)
python atm_security_owlvit.py --evaluate --masked-sample 10 --unmasked-sample 10

# Expected output:
# Total gambar: 20
# Akurasi: 0.85-0.95 (normal range)
```

---

## 📁 Directory Structure After Setup

```
ATM_Secure/
├── ✅ atm_security_owlvit.py
├── ✅ atm_transaction_simulator.py
├── ✅ atm_security_evaluation.py
├── ✅ examples.py
├── ✅ config.json
├── ✅ README.md
├── ✅ DOCUMENTATION.md
├── ✅ PROJECT_SUMMARY.md
├── ✅ SETUP.md (this file)
└── datasets/
    ├── ✅ simple/
    │   ├── simple1.jpg
    │   ├── simple2.jpg
    │   └── ... (~3900 files)
    └── ✅ Human Faces Dataset/
        ├── Real Images/
        └── AI-Generated Images/
```

---

## 🔧 Environment Variables (Optional)

### Use CPU Only

```bash
export CUDA_VISIBLE_DEVICES=""
python atm_security_owlvit.py --image photo.jpg
```

### Use Specific GPU

```bash
export CUDA_VISIBLE_DEVICES=0  # GPU 0
python atm_security_owlvit.py --image photo.jpg
```

### Set Model Cache Directory

```bash
export HF_HOME=/path/to/cache
python atm_security_owlvit.py --image photo.jpg
```

---

## 📦 Troubleshooting Setup

### Issue: "No module named 'transformers'"

**Solution:**
```bash
pip install --upgrade transformers

# If still failing, reinstall all
pip uninstall -y transformers torch && pip install transformers torch
```

### Issue: "CUDA out of memory"

**Solution:**
```bash
# Use CPU
export CUDA_VISIBLE_DEVICES=""
python atm_security_owlvit.py --image photo.jpg

# Or reduce batch size (edit code if needed)
```

### Issue: "Model download fails / Timeout"

**Solution:**
```bash
# Download manually with longer timeout
python -c "
from transformers import OwlViTProcessor, OwlViTForObjectDetection
processor = OwlViTProcessor.from_pretrained('google/owlvit-base-patch32')
model = OwlViTForObjectDetection.from_pretrained('google/owlvit-base-patch32')
print('Model downloaded successfully')
"

# If network issues persist, can work offline after first download
```

### Issue: "Permission denied" on datasets

**Solution:**
```bash
# Fix permissions
chmod -R 755 datasets/
chmod -R 644 datasets/**/*.jpg

# Verify
ls -la datasets/simple/simple1.jpg
```

### Issue: "Low disk space" during model download

**Solution:**
```bash
# Model is ~500MB, check available space
df -h

# Free up space if needed, or redirect cache
export HF_HOME=/mnt/external/cache  # Different drive
python atm_security_owlvit.py --image photo.jpg
```

---

## 🧪 Validation Checklist

After setup, verify everything works:

- [ ] Virtual environment activated
- [ ] PyTorch installed and working
- [ ] Transformers installed and working
- [ ] PIL/numpy installed
- [ ] Datasets present and accessible
- [ ] Single image check works
- [ ] Evaluation runs without errors
- [ ] GPU detected (if applicable)

---

## 📊 Expected File Sizes

After successful setup:

| Item | Size |
|------|------|
| atm_security_owlvit.py | ~8 KB |
| atm_transaction_simulator.py | ~7 KB |
| atm_security_evaluation.py | ~9 KB |
| datasets/simple/ | ~800 MB |
| Model cache (~500MB, downloads on first run) | 500 MB |
| **Total** | ~1.3 GB |

---

## 🚀 Next Steps After Setup

1. **Run Examples**
   ```bash
   python examples.py --example 1
   python examples.py --all
   ```

2. **Test Your Own Images**
   ```bash
   python atm_security_owlvit.py --image /path/to/your/photo.jpg
   ```

3. **Run Comprehensive Evaluation**
   ```bash
   python atm_security_evaluation.py --masked-samples 100
   ```

4. **Explore Advanced Features**
   - Read DOCUMENTATION.md for API details
   - Check examples.py for integration patterns
   - Experiment with different thresholds in config.json

---

## 💡 Pro Tips

### Tip 1: First Run is Slowest
- Model downloads on first run (~500MB)
- First inference is slower (~1-2 seconds)
- Subsequent runs are faster

### Tip 2: Batch Processing for Speed
- Process multiple images together for efficiency
- Use `atm_transaction_simulator.py --batch` for batch mode

### Tip 3: GPU Acceleration
- If you have GPU, it will auto-detect
- GPU makes 2-4x faster (~0.2s vs 0.5s per image)

### Tip 4: Adjust Thresholds for Your Use Case
- Stricter: Lower face_threshold for more sensitivity
- Permissive: Raise occlusion_threshold to reduce false positives
- Use examples.py #9 to compare

### Tip 5: Monitor Memory Usage
- CPU mode: ~3-6GB RAM
- GPU mode: ~2-4GB GPU VRAM + 1-2GB RAM
- Monitor with `nvidia-smi` (GPU) or `top` (CPU)

---

## 📞 Support

### If Setup Fails

1. Check Python version: `python --version` (need 3.8+)
2. Check internet: Download hangs → check connection
3. Check disk space: `df -h` (need ~2GB free)
4. Check permissions: Can write to ./datasets/?
5. Try clean reinstall: 
   ```bash
   pip uninstall -y torch transformers
   pip install torch transformers
   ```

### Getting Help

1. Read error message carefully
2. Check DOCUMENTATION.md for API
3. Look at examples.py for usage patterns
4. Review README.md troubleshooting section

---

## ✅ Setup Complete!

You're ready to use the ATM Security System. Start with:

```bash
python atm_security_owlvit.py --help
```

or run an example:

```bash
python examples.py --example 1
```

---

**Last Updated**: 2026-06-11
