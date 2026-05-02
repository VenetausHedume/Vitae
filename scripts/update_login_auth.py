import re

file_path = r"C:\Users\chigu\vitae\frontend\login.html"
with open(file_path, "r", encoding="utf-8") as f:
    content = f.read()

# 1. Add Supabase JS CDN before </head>
content = content.replace(
    '</head>',
    '<script src="https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2"></script>\n</head>'
)

# 2. Add Supabase init after API constant
content = content.replace(
    'const API=window.location.origin;',
    '''const API=window.location.origin;
const SUPABASE_URL="https://igmcjyutddhvnwjtbcwn.supabase.co";
const SUPABASE_ANON="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImlnbWNqeXV0ZGRodm53anRiY3duIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NzQ2NTgwOTcsImV4cCI6MjA5MDIzNDA5N30.S-j-QU6qLtAMGm0OmH98YskCbSL8wTMhx8EM1L-V0_c";
const sb=supabase.createClient(SUPABASE_URL,SUPABASE_ANON);'''
)

# 3. Replace fake Sign In button
content = content.replace(
    '''onclick="window.location.href='dashboard.html'"''',
    'onclick="doSignIn()"'
)

# 4. Replace fake Sign Up button
content = content.replace(
    'onclick="startOnboard()"',
    'onclick="doSignUp()"'
)

# 5. Add auth functions before theme toggle
auth_script = '''<script>
async function doSignIn(){
  const email=document.querySelector('#panelLogin input[type="email"]').value;
  const pass=document.querySelector('#panelLogin input[type="password"]').value;
  if(!email||!pass){alert('Please enter email and password');return;}
  const btn=document.querySelector('#panelLogin .btn-full');
  const origHTML=btn.innerHTML;btn.textContent='Signing in...';btn.disabled=true;
  const{data,error}=await sb.auth.signInWithPassword({email,password:pass});
  if(error){alert('Sign in failed: '+error.message);btn.innerHTML=origHTML;btn.disabled=false;return;}
  const{data:prof}=await sb.from('user_profiles').select('*').eq('id',data.user.id).single();
  if(prof){
    localStorage.setItem('vitae-profile',JSON.stringify(prof));
    localStorage.setItem('vitae-auth',JSON.stringify({id:data.user.id,email:data.user.email}));
    window.location.href='dashboard.html';
  } else {
    obData.name=data.user.user_metadata?.name||email.split('@')[0];
    window._authUser=data.user;
    curStep=0;document.getElementById('onboardOverlay').classList.add('show');renderStep();
  }
}
async function doSignUp(){
  const name=document.getElementById('signupName').value||'User';
  const email=document.querySelector('#panelSignup input[type="email"]').value;
  const pass=document.querySelector('#panelSignup input[type="password"]').value;
  if(!email||!pass){alert('Please enter all fields');return;}
  if(pass.length<6){alert('Password must be at least 6 characters');return;}
  const btn=document.querySelector('#panelSignup .btn-full');
  const origHTML=btn.innerHTML;btn.textContent='Creating account...';btn.disabled=true;
  const{data,error}=await sb.auth.signUp({email,password:pass,options:{data:{name:name}}});
  if(error){alert('Sign up failed: '+error.message);btn.innerHTML=origHTML;btn.disabled=false;return;}
  if(data.user){
    obData.name=name;
    window._authUser=data.user;
    localStorage.setItem('vitae-auth',JSON.stringify({id:data.user.id,email:data.user.email}));
    curStep=0;document.getElementById('onboardOverlay').classList.add('show');renderStep();
  }
}
</script>
'''
content = content.replace('<button class="theme-toggle"', auth_script + '<button class="theme-toggle"')

# 6. Update finishOnboard to save profile to Supabase
content = content.replace(
    "localStorage.setItem('vitae-profile',JSON.stringify(profile));",
    """localStorage.setItem('vitae-profile',JSON.stringify(profile));
  // Save profile to Supabase user_profiles table
  if(window._authUser){
    try{
      const row={...profile,id:window._authUser.id};
      delete row.created;
      await sb.from('user_profiles').upsert(row);
    }catch(e){console.error('Profile save error:',e);}
  }"""
)

with open(file_path, "w", encoding="utf-8") as f:
    f.write(content)

print("login.html updated with Supabase Auth!")
print("Changes made:")
print("  1. Added Supabase JS CDN")
print("  2. Added Supabase client init")
print("  3. Sign In now uses supabase.auth.signInWithPassword()")
print("  4. Sign Up now uses supabase.auth.signUp()")
print("  5. Profile saved to user_profiles table after onboarding")
print("  6. Auth state saved to localStorage")
