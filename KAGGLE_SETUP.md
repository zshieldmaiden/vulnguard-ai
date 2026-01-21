# Kaggle Veri Seti Kurulum Rehberi

Bu proje, https://www.kaggle.com/datasets/francescomanzoni/vulnerability-management-datasets adresindeki Kaggle veri setini kullanır.

## Adım 1: Kaggle API Token'ı İndir

1. https://www.kaggle.com/settings/account adresine git
2. "Create New API Token" butonuna tıkla
3. Bilgisayarında `kaggle.json` dosyası indirilecek

## Adım 2: Credentials Dosyasını Doğru Yere Koy

macOS/Linux için:
```bash
mkdir -p ~/.kaggle
mv ~/Downloads/kaggle.json ~/.kaggle/
chmod 600 ~/.kaggle/kaggle.json
```

Windows için:
```bash
# kaggle.json dosyasını C:\Users\<USERNAME>\.kaggle\ dizinine koy
```

## Adım 3: Veri Setini İndir

```bash
python3 download_data.py
```

Veya manuel olarak:
```bash
kaggle datasets download -d francescomanzoni/vulnerability-management-datasets -p data/raw --unzip
```

## Adım 4: Veri Setini İşle

```bash
python3 src/data_preprocessing.py
```

## Veri Seti Yapısı

İndirildikten sonra `data/raw/` dizininde şu dosyalar olacak:
- `cve.csv` - CVE verileri
- `epss.csv` - EPSS skorları
- `kev.csv` - CISA KEV (Known Exploited Vulnerabilities)

Bu dosyalar otomatik olarak merge edilecek ve `data/processed/` dizinine kaydedilecek.
