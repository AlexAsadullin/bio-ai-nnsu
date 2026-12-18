# Деплой BioUNN на VPS (Ubuntu 24.04 + Docker + автоматический HTTPS)

## 1. Занять бесплатный домен (DuckDNS)
1. Откройте `https://www.duckdns.org/` и войдите через Google или GitHub.
2. Введите свободное имя (например `biounn` → `biounn.duckdns.org`) и нажмите **add domain**.
3. После покупки VPS впишите IPv4-адрес сервера в поле **current ip** на DuckDNS и нажмите **update ip**.

## 2. Подготовка VPS (1 vCPU / 1–2 GB RAM, локация РФ)
Подключитесь по SSH к серверу и выполните:
```bash
# Добавить 2 GB swap (важно для серверов с 1 GB RAM при сборке фронтенда)
sudo fallocate -l 2G /swapfile && sudo chmod 600 /swapfile && sudo mkswap /swapfile && sudo swapon /swapfile
echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab

# Установить Docker и Docker Compose
curl -fsSL https://get.docker.com | sh
```

## 3. Перенос проекта на сервер
С вашего Mac скопируйте проект (без `node_modules` и `design`):
```bash
rsync -avz --exclude 'frontend/node_modules' --exclude 'frontend/dist' --exclude 'design' \
  /Users/alexasadullin/PycharmProjects/bio_website/ root@<IP_СЕРВЕРА>:/opt/bio_unn/
```

## 4. Указать домен в `.env` на сервере
Добавьте в `/opt/bio_unn/.env` строку:
```env
DOMAIN=biounn.duckdns.org
```
*(Убедитесь, что `GIGACHAT_CREDENTIALS` тоже указан в `.env`.)*

## 5. Запуск с автоматическим HTTPS (Let's Encrypt)
```bash
cd /opt/bio_unn
docker compose -f docker-compose.yml -f docker-compose.prod.yml up --build -d
```
Caddy сам выпустит бесплатный SSL-сертификат Let's Encrypt и откроет сайт по адресу **`https://biounn.duckdns.org`**.
