# Write-Host "Reinstalling mpm_pytorch in editable mode..."
# Push-Location -LiteralPath "libs/MPM-PyTorch"
# pip install -i https://pypi.tuna.tsinghua.edu.cn/simple .
# Pop-Location

# Run main.py
python main.py --json examples/gorilla/deform.json
