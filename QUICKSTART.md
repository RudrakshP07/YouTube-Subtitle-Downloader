# Quick Start Guide

## 🚀 Choose Your Deployment Method

### 1. Local Machine (Development)
```bash
# Clone/download project
cd youtube-subtitle-downloader

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run app
python app.py

# Open http://localhost:5000
```

---

### 2. Docker (Easiest)
```bash
# One command to start everything
docker-compose up --build

# Open http://localhost:5000

# Stop with
docker-compose down
```

---

### 3. Production with Nginx
```bash
# Use production docker-compose
docker-compose -f docker-compose.prod.yml up --build

# Open http://localhost (Port 80)

# Stop with
docker-compose -f docker-compose.prod.yml down
```

---

### 4. Cloud Deployment

#### AWS EC2 (Ubuntu)
```bash
# 1. Launch Ubuntu EC2 instance
# 2. SSH into instance
ssh -i your-key.pem ubuntu@your-instance-ip

# 3. Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER

# 4. Clone repository
git clone <your-repo-url>
cd youtube-subtitle-downloader

# 5. Run with Docker Compose
docker-compose -f docker-compose.prod.yml up -d

# 6. Access via: http://your-instance-ip
```

#### DigitalOcean App Platform
1. Push code to GitHub
2. In DigitalOcean dashboard: Apps → Create App
3. Connect GitHub repo
4. Configure:
   - HTTP Port: 5000
   - Source Directory: /
5. Deploy

#### Railway.app
1. Push to GitHub
2. Go to Railway.app
3. Create new project → Import GitHub repo
4. Add environment variable: PORT=5000
5. Deploy automatically

---

### 5. Virtual Machine (Linode, Vultr, etc.)

```bash
# SSH into your VM
ssh root@your-vm-ip

# Update system
apt update && apt upgrade -y

# Install Docker & Docker Compose
curl -fsSL https://get.docker.com | sh
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Clone project
git clone <your-repo-url>
cd youtube-subtitle-downloader

# Create subtitles directory
mkdir -p subtitles

# Start with Docker Compose
docker-compose -f docker-compose.prod.yml up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f

# Access at: http://your-vm-ip
```

---

## 📋 Comparison

| Method | Setup Time | Ease | Cost | Scalability |
|--------|-----------|------|------|-------------|
| Local | 5 min | ⭐⭐⭐⭐⭐ | Free | Limited |
| Docker | 5 min | ⭐⭐⭐⭐⭐ | Free | Good |
| AWS EC2 | 15 min | ⭐⭐⭐⭐ | $$ | Excellent |
| DigitalOcean App | 5 min | ⭐⭐⭐⭐⭐ | $ | Good |
| Railway | 3 min | ⭐⭐⭐⭐⭐ | Free-$$ | Good |
| VPS (Linode) | 15 min | ⭐⭐⭐⭐ | $ | Excellent |

---

## 🔧 Troubleshooting

### Port Already in Use
```bash
# Change port in docker-compose.yml
# ports:
#   - "8000:5000"

docker-compose up --build
```

### Permission Denied Error
```bash
sudo docker-compose up --build
# Or add user to docker group:
sudo usermod -aG docker $USER
# Then logout and login
```

### Container Crashes
```bash
# Check logs
docker-compose logs

# Rebuild
docker-compose up --build --force-recreate

# Check Python version
python --version  # Should be 3.8+
```

### Can't Download Subtitles
```bash
# Update yt-dlp
pip install --upgrade yt-dlp

# Or in Docker, rebuild:
docker-compose up --build --no-cache
```

---

## 📊 Monitoring

```bash
# View running containers
docker-compose ps

# View logs (real-time)
docker-compose logs -f

# View specific service logs
docker-compose logs subtitle-downloader

# Check resource usage
docker stats

# Stop everything
docker-compose down

# Remove everything including volumes
docker-compose down -v
```

---

## 🔐 Security for Production

### 1. Add SSL Certificate
Edit `nginx.conf`:
```nginx
server {
    listen 443 ssl http2;
    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;
    # ... rest of config
}
```

### 2. Restrict CORS (Edit app.py)
```python
CORS(app, origins=['https://yourdomain.com'])
```

### 3. Add Rate Limiting (nginx.conf)
```nginx
limit_req_zone $binary_remote_addr zone=api:10m rate=10r/s;
location /api/ {
    limit_req zone=api burst=20 nodelay;
}
```

---

## 📈 Performance Tips

1. **Use Nginx with gzip** (already configured)
2. **Enable browser caching** in nginx.conf
3. **Monitor with docker stats**
4. **Scale horizontally** with load balancer
5. **Use CDN** for static files

---

## 🎯 Next Steps

1. **Choose deployment method** above
2. **Follow the setup steps**
3. **Test with a YouTube URL**
4. **Configure security for production**
5. **Set up monitoring and backups**

---

## 📞 Getting Help

- Check logs: `docker-compose logs`
- Review README.md for detailed docs
- Check Python/Docker versions
- Ensure internet connection works
- Try with different YouTube videos

---

**Ready to deploy?** Choose your method above and follow the steps! 🚀
