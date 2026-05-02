file_path = r"C:\Users\chigu\vitae\frontend\login.html"
with open(file_path, "r", encoding="utf-8") as f:
    content = f.read()

# Add debug logging around the fetch call
old_fetch = "const resp=await fetch(API+'/api/weekly-program',"
new_fetch = "console.log('Calling API at:',API+'/api/weekly-program');console.log('Request body:',JSON.stringify({weight_kg:profile.weight_kg,height_cm:profile.height_cm,age:profile.age,sex:profile.sex}).substring(0,200));const resp=await fetch(API+'/api/weekly-program',"

content = content.replace(old_fetch, new_fetch)

# Also add error logging after fetch
old_data = "const data=await resp.json();"
new_data = "console.log('API response status:',resp.status);const data=await resp.json();console.log('API response received, days:',data.days?data.days.length:'NO DAYS');"
content = content.replace(old_data, new_data)

with open(file_path, "w", encoding="utf-8") as f:
    f.write(content)

print("Debug logging added to fetch call.")
