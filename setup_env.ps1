$ErrorActionPreference = "Stop"

Set-Location $PSScriptRoot

if (Get-Command conda -ErrorAction SilentlyContinue) {
    $envList = conda env list
    if ($envList -match "^\s*crawl\s+") {
        Write-Host "Conda environment 'crawl' da ton tai. Dang cap nhat thu vien..."
        conda env update -n crawl -f environment.yml --prune
    }
    else {
        Write-Host "Tao conda environment 'crawl'..."
        conda env create -f environment.yml
    }

    Write-Host ""
    Write-Host "Xong. Chay thu bang lenh:"
    Write-Host "conda activate crawl"
    Write-Host "python main.py"
}
else {
    Write-Host "Khong thay conda. Tao virtualenv du phong tai .venv_crawl..."
    python -m venv .venv_crawl
    .\.venv_crawl\Scripts\python.exe -m pip install --upgrade pip
    .\.venv_crawl\Scripts\python.exe -m pip install -r requirements.txt

    Write-Host ""
    Write-Host "Xong. Chay thu bang lenh:"
    Write-Host ".\.venv_crawl\Scripts\Activate.ps1"
    Write-Host "python main.py"
}
