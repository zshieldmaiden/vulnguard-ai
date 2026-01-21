# 🚀 GitHub'a Yükleme Rehberi

## ✅ Tamamlanan Adımlar

```
✅ Git repository initialized
✅ .gitignore configured
✅ All files staged
✅ Initial commit created
```

---

## 📋 Sonraki Adımlar

### 1️⃣ GitHub'da Yeni Repository Oluştur

1. [GitHub.com](https://github.com)'e git
2. Sağ üst köşede "+" → "New repository" tıkla
3. Repository adı: `vulnguard-ai` (veya istediğin ad)
4. Açıklamayı kopyala: "AI-powered vulnerability risk scoring and security analysis platform"
5. **Public** seç (open source projesi için)
6. "Create repository" tıkla

### 2️⃣ Repository URL'sini Ekle

GitHub'da oluşturduktan sonra, terminal'e bu komutu çalıştır:

```bash
# <USERNAME> yerine GitHub kullanıcı adını yaz
git remote add origin https://github.com/<USERNAME>/vulnguard-ai.git

# Örnek:
# git remote add origin https://github.com/zeynepkaymaz/vulnguard-ai.git
```

### 3️⃣ Branch Adını Güncelle (Opsiyonel)

```bash
# master yerine main kullan (modern standart)
git branch -M main
```

### 4️⃣ Push Et

```bash
git push -u origin main
# veya master kullanıyorsan:
# git push -u origin master
```

### 5️⃣ SSH Anahtarı Kullan (Önerilir)

SSH daha güvenli. Yapılandırmak için:

```bash
# SSH key oluştur
ssh-keygen -t ed25519 -C "zeynep@example.com"

# GitHub'da SSH key'i ekle:
# 1. GitHub Settings → SSH and GPG keys
# 2. "New SSH key"
# 3. Başlık: "My Mac"
# 4. Key'i yapıştır

# Sonra HTTPS yerine SSH kullan:
git remote remove origin
git remote add origin git@github.com:<USERNAME>/vulnguard-ai.git
git push -u origin main
```

---

## 🔍 Hızlı Komut Referansı

```bash
# Mevcut durumu kontrol et
git status

# Remote'u kontrol et
git remote -v

# Logları görüntüle
git log --oneline -5

# Push et
git push

# Pull et (varsa değişiklikler)
git pull
```

---

## 📝 İlk Push Sonrası

GitHub'da yapabileceklerin:

1. **README.md Düzenle** - GitHub otomatik gösterecek
2. **Releases Oluştur** - v1.0.0 tag'i ekle
3. **Issues Aç** - Known issues ve feature requests
4. **Projects Oluştur** - Development board
5. **GitHub Pages Aktif Et** - Dokumentasyon için

---

## 🔐 Güvenlik Notları

```
✅ Credentials .env'de (push etme!)
✅ Private data .gitignore'da (push etme!)
✅ SSH key secure tut
✅ Token'ları sıfırla (expose olduysa)
```

---

## 📊 Commit Tarihi

```bash
# Geçmiş commit'i tarih ile ekle (varsa)
GIT_AUTHOR_DATE="2026-01-21 12:00:00" \
GIT_COMMITTER_DATE="2026-01-21 12:00:00" \
git commit --amend --no-edit
```

---

## 🎯 Başarıyla Tamamlandıktan Sonra

```
✅ Repository oluşturuldu
✅ Local commits github'da
✅ Tüm dosyalar ve dokumentasyon GitHub'da
✅ İşbirliği ve contribution hazır!
```

---

**Başarılar! 🚀**
