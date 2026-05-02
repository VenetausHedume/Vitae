file_path = r"C:\Users\chigu\vitae\frontend\login.html"
with open(file_path, "r", encoding="utf-8") as f:
    content = f.read()

# Find and replace the entire finishOnboard function with a robust version
idx1 = content.find("async function finishOnboard()")
brace_count = 0
idx2 = idx1
for i in range(idx1, len(content)):
    if content[i] == '{': brace_count += 1
    elif content[i] == '}':
        brace_count -= 1
        if brace_count == 0:
            idx2 = i + 1
            break

new_func = """async function finishOnboard(){
  collectStepData();
  const r = obData.country || {id:1, iso2:'IN', ppp:24.13, curr:'INR', cont:'Asia', name:'India'};
  const dailyBudget = obData.dailyBudget || 300;
  const profile = {
    name: obData.name || 'User',
    age: obData.age || 28,
    weight_kg: obData.weight || 72,
    height_cm: obData.height || 170,
    sex: obData.sex || 'male',
    activity_level: obData.activity || 'lightly_active',
    country_iso2: r.iso2 || 'IN',
    country_id: r.id || 1,
    ppp_factor: r.ppp || 24.13,
    currency_code: obData.selectedCurrency || r.curr || 'INR',
    continent: r.cont || 'Asia',
    city_tier: 'METRO',
    daily_budget_local: dailyBudget,
    daily_budget_usd: dailyBudget / (r.ppp || 24.13),
    dietary_restrictions: obData.dietary || [],
    allergens: obData.allergens || [],
    eats_beef: !!obData.eats_beef,
    eats_pork: !!obData.eats_pork,
    eats_chicken: !!obData.eats_chicken,
    eats_mutton: !!obData.eats_mutton,
    eats_seafood: !!obData.eats_seafood,
    eats_eggs: !!obData.eats_eggs,
    region_label: r.name || 'India',
    equipment: ['GAS_STOVE'],
    created: Date.now()
  };

  localStorage.setItem('vitae-profile', JSON.stringify(profile));
  console.log('Profile saved to localStorage. Generating plan...');

  // Show loading screen
  document.getElementById('onboardOverlay').innerHTML = `
    <div class="ob-card" id="onboardCard" style="text-align:center">
      <div class="ob-tag">Building Your Plan</div>
      <h2 class="ob-title" style="margin-bottom:1rem">Crafting your personalised plan...<br><em>This takes about a minute.</em></h2>
      <div class="loader" style="width:48px;height:48px;border:3px solid rgba(255,250,245,.1);border-top-color:var(--coral);border-radius:50%;animation:spin 1s linear infinite;margin:1.5rem auto"></div>
      <p style="font-size:.75rem;color:var(--muted);margin-top:1rem" id="loadingStatus">Connecting to server...</p>
    </div>`;

  // Call the API
  const requestBody = {
    weight_kg: profile.weight_kg,
    height_cm: profile.height_cm,
    age: profile.age,
    sex: profile.sex,
    activity_level: profile.activity_level,
    country_id: profile.country_id,
    country_iso2: profile.country_iso2,
    city_tier: profile.city_tier,
    daily_calorie_target: 2000,
    daily_budget_local: profile.daily_budget_local,
    daily_budget_usd: profile.daily_budget_usd,
    currency_code: profile.currency_code,
    ppp_factor: profile.ppp_factor,
    continent: profile.continent,
    dietary_restrictions: profile.dietary_restrictions,
    allergens: profile.allergens,
    eats_beef: profile.eats_beef,
    eats_pork: profile.eats_pork,
    eats_chicken: profile.eats_chicken,
    eats_mutton: profile.eats_mutton,
    eats_seafood: profile.eats_seafood,
    eats_eggs: profile.eats_eggs,
    equipment: profile.equipment,
    ethnicity: null,
    medical_conditions: []
  };

  document.getElementById('loadingStatus').textContent = 'Generating your weekly plan...';
  console.log('Calling API at:', window.location.origin + '/api/weekly-program');
  console.log('Request:', JSON.stringify(requestBody).substring(0, 300));

  try {
    const resp = await fetch(window.location.origin + '/api/weekly-program', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify(requestBody)
    });
    console.log('API response status:', resp.status);
    if (!resp.ok) {
      const errText = await resp.text();
      console.error('API error:', errText);
      document.getElementById('loadingStatus').textContent = 'Error: ' + errText.substring(0, 100);
      return;
    }
    const data = await resp.json();
    console.log('Plan received! Days:', data.days ? data.days.length : 'none');
    localStorage.setItem('vitae-program', JSON.stringify(data));
    document.getElementById('loadingStatus').textContent = 'Plan ready! Loading dashboard...';
    setTimeout(() => { window.location.href = 'dashboard.html'; }, 800);
  } catch(e) {
    console.error('Fetch failed:', e.message);
    document.getElementById('loadingStatus').textContent = 'Connection failed: ' + e.message;
  }
}"""

content = content[:idx1] + new_func + content[idx2:]

with open(file_path, "w", encoding="utf-8") as f:
    f.write(content)

print("finishOnboard completely rewritten - clean and robust")
print("  - No dependency on window._authUser")
print("  - Explicit error display on screen")  
print("  - Console logs at every step")
