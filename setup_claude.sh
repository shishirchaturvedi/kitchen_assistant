#!/bin/bash
# Quick setup script for Claude API integration

echo "🤖 Kitchen Assistant - Claude API Setup"
echo "========================================"
echo ""

# Check if anthropic is installed
python3 -c "import anthropic" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "📦 Installing Anthropic SDK..."
    pip3 install anthropic
    echo "✅ Anthropic SDK installed"
    echo ""
fi

# Get API key
echo "📝 Enter your Claude API key:"
echo "(Get it from: https://console.anthropic.com/settings/keys)"
echo ""
read -p "API Key (starts with sk-ant-): " api_key

if [ -z "$api_key" ]; then
    echo "❌ No API key provided. Exiting."
    exit 1
fi

# Add to shell profile
echo ""
echo "💾 Saving to shell profile..."

SHELL_PROFILE=""
if [ -f "$HOME/.zshrc" ]; then
    SHELL_PROFILE="$HOME/.zshrc"
elif [ -f "$HOME/.bash_profile" ]; then
    SHELL_PROFILE="$HOME/.bash_profile"
elif [ -f "$HOME/.bashrc" ]; then
    SHELL_PROFILE="$HOME/.bashrc"
fi

if [ ! -z "$SHELL_PROFILE" ]; then
    # Check if already exists
    if grep -q "ANTHROPIC_API_KEY" "$SHELL_PROFILE"; then
        echo "⚠️  API key already exists in $SHELL_PROFILE"
        echo "Please update it manually if needed."
    else
        echo "" >> "$SHELL_PROFILE"
        echo "# Claude API for Kitchen Assistant" >> "$SHELL_PROFILE"
        echo "export ANTHROPIC_API_KEY=\"$api_key\"" >> "$SHELL_PROFILE"
        echo "✅ Added to $SHELL_PROFILE"
    fi
fi

# Set for current session
export ANTHROPIC_API_KEY="$api_key"
echo "✅ Set for current session"

echo ""
echo "🎉 Setup Complete!"
echo ""
echo "Next steps:"
echo "1. Restart your terminal (or run: source $SHELL_PROFILE)"
echo "2. Start the app: python app.py"
echo "3. Look for: '✅ Claude API initialized (using Claude Sonnet 4)'"
echo ""
echo "🚀 You're ready to use Claude API!"
