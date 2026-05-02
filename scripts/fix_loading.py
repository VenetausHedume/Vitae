file_path = r"C:\Users\chigu\vitae\frontend\login.html"
with open(file_path, "r", encoding="utf-8") as f:
    content = f.read()

# Remove the loading screen DOM manipulation - it's crashing
# Just keep a simple overlay and go straight to the fetch
old_block = """  // Show loading screen
  document.getElementById('onboardOverlay').innerHTML = `
    <div class="ob-card" id="onboardCard" style="text-align:center">
      <div class="ob-tag">Building Your Plan</div>
      <h2 class="ob-title" style="margin-bottom:1rem">Crafting your personalised plan...<br><em>This takes about a minute.</em></h2>
      <div class="loader" style="width:48px;height:48px;border:3px solid rgba(255,250,245,.1);border-top-color:var(--coral);border-radius:50%;animation:spin 1s linear infinite;margin:1.5rem auto"></div>
      <p style="font-size:.75rem;color:var(--muted);margin-top:1rem" id="loadingStatus">Connecting to server...</p>
    </div>`;

  // Call the API
  const requestBody = {"""

new_block = """  // Show simple loading state
  const overlay = document.getElementById('onboardOverlay');
  if (overlay) {
    const card = overlay.querySelector('.ob-card, #onboardCard');
    if (card) card.innerHTML = '<div style="text-align:center;padding:2rem"><div style="font-size:1rem;color:var(--coral);margin-bottom:1rem">Building your plan...</div><div style="font-size:.75rem;color:var(--muted)">This takes 2-3 minutes. Please wait.</div></div>';
  }

  // Call the API
  const requestBody = {"""

content = content.replace(old_block, new_block)

# Fix the loadingStatus references that no longer exist
content = content.replace(
    "document.getElementById('loadingStatus').textContent = 'Generating your weekly plan...';",
    "console.log('Calling API...');"
)
content = content.replace(
    "document.getElementById('loadingStatus').textContent = 'Error: ' + errText.substring(0, 100);",
    "alert('API Error: ' + errText.substring(0, 200));"
)
content = content.replace(
    "document.getElementById('loadingStatus').textContent = 'Plan ready! Loading dashboard...';",
    "console.log('Plan ready! Redirecting...');"
)
content = content.replace(
    "document.getElementById('loadingStatus').textContent = 'Connection failed: ' + e.message;",
    "alert('Connection failed: ' + e.message);"
)

with open(file_path, "w", encoding="utf-8") as f:
    f.write(content)

print("Fixed! Loading screen DOM manipulation removed.")
print("fetch call will now fire without any blocking DOM operations.")
