# 🚀 How to Run Green Route AI

## ✅ **Fixed Issues:**
- ❌ **BEFORE**: `ModuleNotFoundError: No module named 'flask_cors'`
- ✅ **AFTER**: All dependencies properly installed in virtual environment

## 🔧 **How to Start the Server:**

### **Always use these commands:**
```bash
cd /home/codewithmishu/GreenRouteAI
source venv/bin/activate
python app.py
```

### **Important Notes:**
- ⚠️ **Never run `python app.py` without activating the virtual environment first!**
- ✅ You must run `source venv/bin/activate` every time before starting the server
- 🌐 Server will be available at: http://localhost:5000

## 🎯 **Quick Start Guide:**

1. **Open Terminal**
2. **Navigate to project:**
   ```bash
   cd /home/codewithmishu/GreenRouteAI
   ```
3. **Activate virtual environment:**
   ```bash
   source venv/bin/activate
   ```
4. **Start server:**
   ```bash
   python app.py
   ```
5. **Open browser:** http://localhost:5000

## 🧪 **Test the API:**
```bash
# Test reverse geocoding
curl "http://127.0.0.1:5000/api/reverse-geocode?lat=31.6540&lng=76.5404"

# Test route calculation
curl -X POST http://127.0.0.1:5000/api/route \
  -H "Content-Type: application/json" \
  -d '{"pickup": "Hamirpur, Himachal Pradesh", "dropoff": "Bharari, Himachal Pradesh", "vehicle_type": "bike", "fuel_type": "petrol", "mileage": 45}'
```

## ✅ **Your Project Status:**
- 🌿 **Green Route AI**: Fully working
- 📍 **Location Detection**: Enhanced accuracy without Google APIs
- 💰 **Cost**: $0 - Completely free
- 🗺️ **Maps**: Beautiful interface with multiple providers
- ⚡ **Performance**: Fast and reliable

**Everything is working perfectly! No more billing issues!** 🎉