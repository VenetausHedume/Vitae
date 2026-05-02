file_path = r"C:\Users\chigu\vitae\frontend\login.html"
with open(file_path, "r", encoding="utf-8") as f:
    content = f.read()

# Check what version we have
idx = content.find("async function finishOnboard")
snippet = content[idx:idx+300] if idx > 0 else "NOT FOUND"
print("Current finishOnboard start:")
print(snippet)
print()
print("Contains 'Calling API at:':", "Calling API at:" in content)
print("Contains old fetch pattern:", "fetch(API+'/api/weekly-program'" in content)
print("Contains new fetch pattern:", "fetch(window.location.origin + '/api/weekly-program'" in content)
