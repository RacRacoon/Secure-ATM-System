#!/usr/bin/env python
"""
ATM Interactive Simulator with Face Verification
Simulasi interaktif mesin ATM dengan verifikasi wajah menggunakan OWL-ViT dan OpenCV.
"""

import os
import sys
import time
import random
import cv2
from PIL import Image
from pathlib import Path

from atm_security_owlvit import ATMSecuritySystem
from atm_transaction_simulator import ATMTransactionSimulator

# ANSI colors for beautiful terminal output
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
BLUE = "\033[94m"
BOLD = "\033[1m"
RESET = "\033[0m"

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def print_header():
    clear_screen()
    print(f"{CYAN}{BOLD}" + "=" * 60)
    print("                 ATM SECURE MANDIRI SIMULATOR")
    print("         Keamanan Maksimal dengan Verifikasi Wajah AI")
    print("=" * 60 + f"{RESET}\n")

def get_webcam_frame(camera_index=0, countdown_seconds=3):
    """Membuka webcam, menampilkan preview hitung mundur, dan mengambil satu frame untuk verifikasi."""
    cap = cv2.VideoCapture(camera_index)
    if not cap.isOpened():
        print(f"\n{RED}Error: Kamera tidak terdeteksi! Silakan gunakan mode gambar test.{RESET}")
        return None

    print(f"\n{YELLOW}Kamera aktif. Harap menghadap ke kamera...{RESET}")
    
    start_time = time.time()
    captured_frame = None

    while True:
        ret, frame = cap.read()
        if not ret:
            print(f"{RED}Error: Gagal membaca frame dari webcam.{RESET}")
            break

        # Tampilkan hitung mundur pada frame
        elapsed = time.time() - start_time
        remaining = max(0, int(countdown_seconds - elapsed))
        
        display_frame = frame.copy()
        
        # Gambar kotak fokus di tengah layar
        h, w, _ = display_frame.shape
        cv2.rectangle(display_frame, (w//4, h//4), (3*w//4, 3*h//4), (255, 255, 0), 2)
        
        if remaining > 0:
            cv2.putText(display_frame, f"Verifikasi dalam: {remaining}s", (w//4, h//4 - 10), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        else:
            cv2.putText(display_frame, "MENGAMBIL GAMBAR...", (w//4, h//4 - 10), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

        cv2.imshow("ATM Camera Verification", display_frame)
        
        # Tunggu 1ms atau tombol 'q' ditekan
        if cv2.waitKey(1) & 0xFF == ord('q'):
            print(f"\n{RED}Verifikasi dibatalkan oleh pengguna.{RESET}")
            break

        if elapsed >= countdown_seconds:
            captured_frame = frame
            # Ambil beberapa frame tambahan untuk memastikan kamera auto-exposure sudah stabil
            for _ in range(5):
                cap.read()
            break

    cap.release()
    cv2.destroyAllWindows()
    return captured_frame

def select_test_image():
    """Fallback mode: Memilih gambar tes dari dataset jika tidak ada webcam."""
    simple_dir = Path("/home/kanz/Documents/softProjects/Python/deepL/ATM_Secure/datasets/simple")
    if not simple_dir.exists():
        print(f"{RED}Direktori dataset tidak ditemukan di: {simple_dir}{RESET}")
        image_path = input(f"\nMasukkan path gambar wajah manual: ").strip()
        return image_path if os.path.exists(image_path) else None

    print(f"\n{CYAN}--- Pilih Gambar Sampel untuk Simulasi ---{RESET}")
    print("1. Wajah Terbuka / Tanpa Masker (Lolos)")
    print("2. Wajah Menggunakan Masker (Ditolak)")
    print("3. Wajah Bayi Bermasker (Ditolak)")
    print("4. Input Path Gambar Kustom")
    
    choice = input(f"\nPilih opsi (1-4): ").strip()
    if choice == "1":
        return str(simple_dir / "simple1806.jpg")
    elif choice == "2":
        return str(simple_dir / "simple3925.jpg")
    elif choice == "3":
        return str(simple_dir / "simple1.jpg")
    elif choice == "4":
        path = input(f"Masukkan path gambar (.jpg/.png): ").strip()
        if os.path.exists(path):
            return path
        print(f"{RED}File tidak ditemukan!{RESET}")
    return None

def main():
    # Inisialisasi sistem deteksi
    print_header()
    print(f"{YELLOW}Sedang menginisialisasi model OWL-ViT. Harap tunggu...{RESET}")
    try:
        security_system = ATMSecuritySystem()
        simulator = ATMTransactionSimulator(security_system)
    except Exception as e:
        print(f"\n{RED}Gagal menginisialisasi sistem: {e}{RESET}")
        return

    # Buat direktori output jika belum ada
    output_dir = Path("./webcam_outputs")
    output_dir.mkdir(exist_ok=True)

    user_balance = 5000000.0  # Rp 5.000.000 saldo awal
    face_failures = 0
    atm_locked = False

    while True:
        if atm_locked:
            clear_screen()
            print(f"{RED}{BOLD}" + "=" * 60)
            print("                [!] ATM SECURE DIKUNCI [!]")
            print("=" * 60 + f"{RESET}")
            print(f"\n{RED}Sistem mendeteksi kegagalan deteksi wajah sebanyak 3 kali beruntun.{RESET}")
            print("Demi keamanan rekening Anda, layanan ATM ini telah diblokir sementara.")
            print("\nSilakan hubungi customer service kami atau kunjungi cabang terdekat.")
            print(f"{CYAN}Call Center Secure Mandiri: 14045{RESET}")
            print(f"{CYAN}ID Mesin ATM              : ATM-SECURE-009A{RESET}")
            print(f"{RED}{BOLD}" + "=" * 60 + f"{RESET}\n")
            try:
                input(f"{YELLOW}Tekan [ENTER] untuk memasukkan kartu kembali (Admin Reset)...{RESET}")
                reset_code = input("Masukkan kode reset Admin/Petugas untuk membuka kunci: ").strip()
                if reset_code == "999999":
                    atm_locked = False
                    face_failures = 0
                    print(f"\n{GREEN}ATM Berhasil Dibuka Kembali!{RESET}")
                    time.sleep(2)
                    continue
                else:
                    print(f"\n{RED}Kode reset salah. ATM tetap terkunci.{RESET}")
                    time.sleep(2)
                    continue
            except KeyboardInterrupt:
                print(f"\n\n{RED}Program dihentikan oleh pengguna. Sampai jumpa!{RESET}")
                sys.exit(0)

        print_header()
        print(f"{BOLD}Selamat Datang di ATM Secure!{RESET}\n")
        
        # Step 1: Input PIN (Simulated)
        pin = input("Masukkan PIN Anda (6 digit): ").strip()
        if len(pin) != 6 or not pin.isdigit():
            print(f"\n{RED}PIN tidak valid! Harus 6 digit angka.{RESET}")
            time.sleep(2)
            continue
        
        # Menu Transaksi
        print_header()
        print(f"Saldo Anda: {GREEN}Rp {user_balance:,.0f}{RESET}\n")
        print("Menu Transaksi:")
        print("1. Tarik Tunai Rp 100.000")
        print("2. Tarik Tunai Rp 500.000")
        print("3. Tarik Tunai Rp 1.000.000")
        print("4. Tarik Tunai (Jumlah Lain)")
        print("5. Keluar")
        
        menu_choice = input(f"\nPilih menu (1-5): ").strip()
        if menu_choice == "5":
            print(f"\n{GREEN}Terima kasih telah menggunakan ATM Secure Mandiri. Sampai jumpa!{RESET}")
            break

        amount = 0.0
        if menu_choice == "1":
            amount = 100000.0
        elif menu_choice == "2":
            amount = 500000.0
        elif menu_choice == "3":
            amount = 1000000.0
        elif menu_choice == "4":
            try:
                amount = float(input("Masukkan jumlah penarikan (kelipatan Rp 50.000): "))
                if amount <= 0 or amount % 50000 != 0:
                    print(f"\n{RED}Jumlah harus positif dan kelipatan Rp 50.000!{RESET}")
                    time.sleep(2)
                    continue
            except ValueError:
                print(f"\n{RED}Input tidak valid!{RESET}")
                time.sleep(2)
                continue
        else:
            print(f"\n{RED}Pilihan menu tidak tersedia.{RESET}")
            time.sleep(2)
            continue

        if amount > user_balance:
            print(f"\n{RED}Transaksi Ditolak: Saldo tidak mencukupi!{RESET}")
            time.sleep(2.5)
            continue

        # Step 2: Pilih Mode Input Wajah (Kamera / Gambar)
        print_header()
        print(f"Transaksi: {BOLD}Tarik Tunai Rp {amount:,.0f}{RESET}")
        print("-" * 40)
        print("Untuk keamanan transaksi, sistem memerlukan verifikasi wajah.")
        print("Pilih metode pemindaian:")
        print("1. Gunakan Kamera / Webcam Aktif (Real-time)")
        print("2. Gunakan Gambar Contoh dari Dataset (Simulasi Gambar)")
        
        verify_mode = input(f"\nPilih metode (1-2): ").strip()
        
        temp_image_path = None
        
        if verify_mode == "1":
            # Pindai wajah dari webcam
            frame = get_webcam_frame(camera_index=0)
            if frame is None:
                print(f"\n{RED}Gagal mengambil frame webcam. Verifikasi dibatalkan.{RESET}")
                time.sleep(2.5)
                continue
            
            # Simpan sementara frame yang diambil
            temp_image_path = str(output_dir / "temp_atm_scan.jpg")
            cv2.imwrite(temp_image_path, frame)
            
        elif verify_mode == "2":
            # Pilih gambar dari dataset
            temp_image_path = select_test_image()
            if not temp_image_path:
                print(f"\n{RED}Gambar contoh tidak valid. Transaksi dibatalkan.{RESET}")
                time.sleep(2.5)
                continue
        else:
            print(f"\n{RED}Metode tidak valid. Transaksi dibatalkan.{RESET}")
            time.sleep(2)
            continue

        # Step 3: Proses Verifikasi Wajah AI
        print_header()
        print(f"{YELLOW}Sedang memproses verifikasi wajah dengan OWL-ViT AI...{RESET}")
        
        # Panggil simulator transaksi
        result = simulator.process_transaction(temp_image_path, amount=amount, verbose=False)
        
        # Buat receipt beranotasi
        receipt_filename = f"receipt_{int(time.time())}.jpg"
        receipt_path = str(output_dir / receipt_filename)
        simulator.create_receipt(result, receipt_path)
        
        time.sleep(1.5)  # Beri jeda dramatis
        
        # Tampilkan Hasil Transaksi
        print_header()
        
        # Cek apakah wajah terdeteksi
        face_detected = result["face_confidence"] >= security_system.face_threshold
        
        if not face_detected:
            face_failures += 1
            print(f"{RED}{BOLD}⚠ PERINGATAN: Wajah tidak terdeteksi! (Percobaan {face_failures}/3){RESET}")
            if face_failures >= 3:
                atm_locked = True
                print(f"{RED}{BOLD}Sistem mendeteksi 3 kegagalan beruntun. ATM akan dikunci setelah sesi ini!{RESET}")
            print("-" * 60)
        else:
            # Jika wajah terdeteksi (meskipun diblokir karena masker/kacamata), reset counter
            face_failures = 0

        if result["status"] == "APPROVED":
            user_balance -= amount
            print(f"{GREEN}{BOLD}✔ VERIFIKASI BERHASIL!{RESET}")
            print(f"{GREEN}Transaksi Disetujui. Silakan ambil uang Anda.{RESET}")
            print("-" * 60)
            print(f"Jumlah Penarikan : {BOLD}Rp {amount:,.0f}{RESET}")
            print(f"Sisa Saldo       : {BOLD}Rp {user_balance:,.0f}{RESET}")
        else:
            print(f"{RED}{BOLD}✘ VERIFIKASI GAGAL!{RESET}")
            print(f"{RED}Transaksi Ditolak demi keamanan.{RESET}")
            print("-" * 60)
            print(f"Alasan Penolakan : {YELLOW}{result['reason']}{RESET}")
            print(f"Saran            : Pastikan wajah tidak tertutup masker, kacamata hitam,")
            print(f"                   dan posisikan wajah tepat di depan kamera.")
            
        print("-" * 60)
        print(f"Log keyakinan model (Confidence Scores):")
        print(f" - Pendeteksian Wajah : {result['face_confidence']:.4f} (Min: {security_system.face_threshold})")
        print(f" - Penggunaan Masker  : {result['mask_confidence']:.4f} (Max: {security_system.occlusion_threshold})")
        print(f" - Kacamata Hitam     : {result['sunglasses_confidence']:.4f} (Max: {security_system.occlusion_threshold})")
        print(f" - Fitur Wajah Jelas  : {result['facial_features_confidence']:.4f} (Min: {security_system.visible_feature_threshold})")
        print("-" * 60)
        print(f"Struk transaksi disimpan di: {CYAN}{receipt_path}{RESET}")
        
        # Bersihkan temp file hasil webcam agar tidak menumpuk
        if verify_mode == "1" and os.path.exists(temp_image_path):
            try:
                os.remove(temp_image_path)
            except Exception:
                pass

        if atm_locked:
            input(f"\nTekan {BOLD}[ENTER]{RESET} untuk memproses penguncian sistem...")
        else:
            input(f"\nTekan {BOLD}[ENTER]{RESET} untuk melanjutkan...")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n{RED}Program dihentikan oleh pengguna. Sampai jumpa!{RESET}")
        sys.exit(0)
