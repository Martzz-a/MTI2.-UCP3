# bph_paper_package_v8.1

Paket ini berisi kode simulasi eksploratif untuk model penyebaran risiko BPH
berbasis SIS diskrit pada grid 5x5 petak sawah.

## Model

Model utama adalah SIS diskrit:

```text
r_i(t+1) = (1-delta) r_i(t) + (1-r_i(t)) [1 - exp(-beta sum_j W_ij r_j(t))]
```

Topologi skenario utama:

- S1: E4 von Neumann, sumber tengah
- S2: E8 Moore, empat sumber sudut homogen
- S3: E2 lokal d <= 2 unit petak, lima sumber

## Cara Menjalankan

Jalankan seluruh pipeline dari folder paket:

```bash
python run_all.py
```

Tahap terpisah juga tersedia:

```bash
python run_all.py --stage simulate
python run_all.py --stage validate
python run_all.py --stage visualize
python run_all.py --stage analyze
```

## Parameter Utama

Parameter baseline:

```text
beta  = 0.3
delta = 0.1
```

Keduanya adalah parameter eksploratif untuk menjalankan simulasi, bukan
parameter biologis final atau hasil kalibrasi lapangan.

## Batas Klaim

Paket ini selaras dengan Fondasi Matematis BPH v8.1 dan H13-H14 v8.1 sebagai
paket simulasi eksploratif. Gap G2 belum selesai karena beta dan delta SIS
spasial belum dikalibrasi. Gap G6 juga belum selesai karena validasi terhadap
tren data [14] menunggu model intervensi.

Output seperti M2, M3, dan M4 hanya boleh dibaca sebagai hasil eksploratif pada
parameter baseline di atas. Hasil ini bukan bukti kondisi biologis final,
bukan validasi lapangan, dan bukan rekomendasi pengendalian.

## Output

Pipeline menulis hasil ke:

- `results/figures/`
- `results/tables/`
- `results/json/`

File data antara disimpan di:

- `data/processed/`

## Dependensi

Dependensi minimal tercantum di `requirements.txt`.
