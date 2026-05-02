file_path = r"C:\Users\chigu\vitae\frontend\login.html"
with open(file_path, "r", encoding="utf-8") as f:
    content = f.read()

# Replace the entire doSignUp function
old_signup_start = "async function doSignUp(){"
old_signup_end = "\n}"
# Find the function boundaries more precisely
idx1 = content.find("async function doSignUp(){")
# Find the closing brace of this function
brace_count = 0
idx2 = idx1
for i in range(idx1, len(content)):
    if content[i] == '{': brace_count += 1
    elif content[i] == '}': 
        brace_count -= 1
        if brace_count == 0:
            idx2 = i + 1
            break

old_func = content[idx1:idx2]

new_func = """async function doSignUp(){
  const name=document.getElementById('signupName').value||'User';
  const email=document.querySelector('#panelSignup input[type="email"]').value;
  const pass=document.querySelector('#panelSignup input[type="password"]').value;
  if(!email||!pass){alert('Please enter all fields');return;}
  if(pass.length<6){alert('Password must be at least 6 characters');return;}
  const btn=document.querySelector('#panelSignup .btn-full');
  const origHTML=btn.innerHTML;btn.textContent='Creating account...';btn.disabled=true;
  const{data,error}=await sb.auth.signUp({email,password:pass,options:{data:{name:name}}});
  if(error){alert('Sign up failed: '+error.message);btn.innerHTML=origHTML;btn.disabled=false;return;}
  // Account created - show success and switch to sign in
  btn.innerHTML=origHTML;btn.disabled=false;
  alert('Account created successfully! Please sign in.');
  // Switch to sign in tab and pre-fill email
  switchTab('login');
  document.querySelector('#panelLogin input[type="email"]').value=email;
  document.querySelector('#panelLogin input[type="password"]').focus();
}"""

content = content[:idx1] + new_func + content[idx2:]

with open(file_path, "w", encoding="utf-8") as f:
    f.write(content)

print("Signup flow updated!")
print("  - After signup: shows 'Account created' alert")
print("  - Switches to Sign In tab with email pre-filled")
print("  - No more 'check your email' page")
