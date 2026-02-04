#!/bin/bash

# Green Route AI - Quick Deployment Script

echo "╔════════════════════════════════════════════════════════════════╗"
echo "║                                                                ║"
echo "║   🚀 GREEN ROUTE AI - DEPLOYMENT SETUP                        ║"
echo "║                                                                ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""

# Check if git is initialized
if [ ! -d .git ]; then
    echo "📦 Initializing Git repository..."
    git init
    echo "✅ Git initialized"
else
    echo "✅ Git already initialized"
fi

# Check if .gitignore exists
if [ ! -f .gitignore ]; then
    echo "❌ .gitignore not found!"
    exit 1
else
    echo "✅ .gitignore found"
fi

# Check if requirements.txt exists
if [ ! -f requirements.txt ]; then
    echo "❌ requirements.txt not found!"
    exit 1
else
    echo "✅ requirements.txt found"
fi

# Check if Procfile exists
if [ ! -f Procfile ]; then
    echo "❌ Procfile not found!"
    exit 1
else
    echo "✅ Procfile found"
fi

echo ""
echo "📋 Files ready for deployment:"
echo "   • .gitignore"
echo "   • requirements.txt"
echo "   • Procfile"
echo "   • runtime.txt"
echo ""

# Add all files
echo "📦 Adding files to git..."
git add .

# Show status
echo ""
echo "📊 Git status:"
git status --short

echo ""
echo "╔════════════════════════════════════════════════════════════════╗"
echo "║                                                                ║"
echo "║   ✅ READY TO DEPLOY!                                          ║"
echo "║                                                                ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""
echo "Next steps:"
echo ""
echo "1. Commit your changes:"
echo "   git commit -m \"Initial deployment - Green Route AI\""
echo ""
echo "2. Create GitHub repository:"
echo "   • Go to: https://github.com/new"
echo "   • Name it: GreenRouteAI"
echo "   • Don't initialize with README"
echo ""
echo "3. Push to GitHub:"
echo "   git remote add origin https://github.com/YOUR_USERNAME/GreenRouteAI.git"
echo "   git branch -M main"
echo "   git push -u origin main"
echo ""
echo "4. Deploy on Render:"
echo "   • Go to: https://render.com"
echo "   • New Web Service"
echo "   • Connect your GitHub repo"
echo "   • Deploy!"
echo ""
echo "📖 Full guide: See DEPLOYMENT.md"
echo ""
