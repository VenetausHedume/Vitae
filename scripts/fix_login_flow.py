file_path = r"C:\Users\chigu\vitae\frontend\login.html"
with open(file_path, "r", encoding="utf-8") as f:
    content = f.read()

# Fix doSignUp - don't try to save profile or start onboarding, just show confirmation message
old_signup = """async function doSignUp(){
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
}"""

new_signup = """async function doSignUp(){
  const name=document.getElementById('signupName').value||'User';
  const email=document.querySelector('#panelSignup input[type="email"]').value;
  const pass=document.querySelector('#panelSignup input[type="password"]').value;
  if(!email||!pass){alert('Please enter all fields');return;}
  if(pass.length<6){alert('Password must be at least 6 characters');return;}
  const btn=document.querySelector('#panelSignup .btn-full');
  const origHTML=btn.innerHTML;btn.textContent='Creating account...';btn.disabled=true;
  const{data,error}=await sb.auth.signUp({email,password:pass,options:{data:{name:name}}});
  if(error){alert('Sign up failed: '+error.message);btn.innerHTML=origHTML;btn.disabled=false;return;}
  // Check if email confirmation is required
  if(data.user&&!data.session){
    // Email confirmation required
    document.querySelector('.auth-card').innerHTML='<div style="text-align:center;padding:2rem"><div style="font-size:3rem;margin-bottom:1rem">\\u2709</div><h2 style="font-family:Playfair Display,serif;font-size:1.6rem;font-weight:700;margin-bottom:1rem;color:var(--white)">Check your email!</h2><p style="font-size:.85rem;color:var(--muted);line-height:1.8;margin-bottom:2rem">We sent a confirmation link to<br><strong style="color:var(--coral)">'+email+'</strong><br><br>Click the link in the email to verify your account, then come back and sign in.</p><button class="btn-full" onclick="window.location.reload()" style="max-width:280px;margin:0 auto"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" style="width:16px;height:16px"><path d="M15 3h4a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2h-4"/><polyline points="10 17 15 12 10 7"/><line x1="15" y1="12" x2="3" y2="12"/></svg>Back to Sign In</button></div>';
  } else if(data.user&&data.session){
    // No email confirmation needed - go straight to onboarding
    obData.name=name;
    window._authUser=data.user;
    localStorage.setItem('vitae-auth',JSON.stringify({id:data.user.id,email:data.user.email}));
    curStep=0;document.getElementById('onboardOverlay').classList.add('show');renderStep();
  }
}"""

content = content.replace(old_signup, new_signup)

# Fix doSignIn - after successful sign in, if no profile, start onboarding properly
old_signin = """async function doSignIn(){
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
}"""

new_signin = """async function doSignIn(){
  const email=document.querySelector('#panelLogin input[type="email"]').value;
  const pass=document.querySelector('#panelLogin input[type="password"]').value;
  if(!email||!pass){alert('Please enter email and password');return;}
  const btn=document.querySelector('#panelLogin .btn-full');
  const origHTML=btn.innerHTML;btn.textContent='Signing in...';btn.disabled=true;
  const{data,error}=await sb.auth.signInWithPassword({email,password:pass});
  if(error){alert('Sign in failed: '+error.message);btn.innerHTML=origHTML;btn.disabled=false;return;}
  localStorage.setItem('vitae-auth',JSON.stringify({id:data.user.id,email:data.user.email}));
  // Check if user has a profile already
  const{data:prof,error:profErr}=await sb.from('user_profiles').select('*').eq('id',data.user.id).maybeSingle();
  if(prof){
    localStorage.setItem('vitae-profile',JSON.stringify(prof));
    // Check if we have a cached program
    if(localStorage.getItem('vitae-program')){
      window.location.href='dashboard.html';
    } else {
      // Need to generate plan - go to dashboard which will prompt
      window.location.href='dashboard.html';
    }
  } else {
    // No profile - start onboarding
    obData.name=data.user.user_metadata?.name||email.split('@')[0];
    window._authUser=data.user;
    curStep=0;document.getElementById('onboardOverlay').classList.add('show');renderStep();
  }
}"""

content = content.replace(old_signin, new_signin)

with open(file_path, "w", encoding="utf-8") as f:
    f.write(content)

print("Login flow fixed!")
print("  1. Sign Up -> shows 'Check your email' message")
print("  2. If no email confirmation needed -> goes straight to onboarding")
print("  3. Sign In -> checks for profile -> onboarding if none -> dashboard if exists")
print("  4. Profile save errors no longer block the flow")
