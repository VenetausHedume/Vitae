file_path = r"C:\Users\chigu\vitae\frontend\login.html"
with open(file_path, "r", encoding="utf-8") as f:
    content = f.read()

# Load countries JS
with open(r"C:\Users\chigu\vitae\scripts\countries_js.txt", "r", encoding="utf-8") as f:
    countries_js = f.read()

# 1. Replace the old REGIONS array + selectedRegion with COUNTRIES array
old_regions_start = "// \u2500\u2500 Region data with country mappings \u2500\u2500"
old_regions_end = "let selectedRegion=null;"
start_idx = content.find(old_regions_start)
end_idx = content.find(old_regions_end) + len(old_regions_end)
if start_idx > 0 and end_idx > start_idx:
    content = content[:start_idx] + "// \u2500\u2500 Country data \u2500\u2500\n" + countries_js + "\nlet selectedCountry=null;\n" + content[end_idx:]
    print("  Replaced REGIONS with COUNTRIES array")

# 2. Replace the buildCustomSelect to use countries
old_build_start = "function buildCustomSelect(placeholder){"
old_build_end_marker = "wrap.appendChild(trigger);wrap.appendChild(dropdown);return wrap;\n}"
bs_start = content.find(old_build_start)
bs_end = content.find(old_build_end_marker) + len(old_build_end_marker)
if bs_start > 0 and bs_end > bs_start:
    new_build = '''function buildCustomSelect(placeholder){
  const wrap=document.createElement('div');wrap.className='custom-select';
  const iconSVG='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" style="width:14px;height:14px;color:rgba(255,250,245,.3);flex-shrink:0"><circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg>';
  const arrowSVG='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"><polyline points="6 9 12 15 18 9"/></svg>';
  const trigger=document.createElement('button');trigger.type='button';trigger.className='cs-trigger';
  trigger.innerHTML=iconSVG+'<span class="cs-placeholder">'+placeholder+'</span><span class="cs-arrow">'+arrowSVG+'</span>';
  const dropdown=document.createElement('div');dropdown.className='cs-dropdown';
  // Group by continent
  const groups={};COUNTRIES.forEach(c=>{const g=c.cont||'Other';if(!groups[g])groups[g]=[];groups[g].push(c);});
  Object.keys(groups).sort().forEach(g=>{
    const lbl=document.createElement('div');lbl.className='cs-group-label';lbl.textContent=g;dropdown.appendChild(lbl);
    groups[g].forEach(c=>{
      const opt=document.createElement('div');opt.className='cs-option';opt.textContent=c.name;
      opt.addEventListener('click',()=>{
        const ph=trigger.querySelector('.cs-placeholder,.cs-value');ph.className='cs-value';ph.textContent=c.name;
        dropdown.querySelectorAll('.cs-option').forEach(o=>o.classList.remove('selected'));opt.classList.add('selected');
        selectedCountry=c;closeDropdown();attachHover();
      });
      dropdown.appendChild(opt);
    });
  });
  function openDropdown(){trigger.classList.add('open');dropdown.classList.add('open');}
  function closeDropdown(){trigger.classList.remove('open');dropdown.classList.remove('open');}
  trigger.addEventListener('click',e=>{e.stopPropagation();trigger.classList.contains('open')?closeDropdown():openDropdown();});
  document.addEventListener('click',closeDropdown);
  dropdown.addEventListener('click',e=>e.stopPropagation());
  wrap.appendChild(trigger);wrap.appendChild(dropdown);return wrap;
}'''
    content = content[:bs_start] + new_build + content[bs_end:]
    print("  Replaced buildCustomSelect with country-based dropdown")

# 3. Replace the steps array entirely
old_steps_start = "const steps=["
old_steps_end_marker = "};\n\nlet curStep=0;"
# Find more precisely
ss = content.find("const steps=[")
se = content.find("let curStep=0;")
if ss > 0 and se > ss:
    new_steps = '''const steps=[
  {
    tag:'Step 1 of 5 &middot; Body',
    title:'Tell us about<br><em>your body.</em>',
    sub:'We use this to calculate your baseline metabolic rate and ideal caloric intake.',
    html:`<div class="ob-grid three">
      <div class="form-group"><label class="form-label">Age</label><div class="input-wrap"><span class="input-icon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg></span><input class="form-input" id="obAge" type="number" placeholder="e.g. 28" min="16" max="99"/></div></div>
      <div class="form-group"><label class="form-label">Weight (kg)</label><div class="input-wrap"><span class="input-icon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M4 7h16l-1.5 9.5a2 2 0 0 1-2 1.5h-9a2 2 0 0 1-2-1.5L4 7z"/><path d="M9 7V5a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1v2"/></svg></span><input class="form-input" id="obWeight" type="number" placeholder="e.g. 72"/></div></div>
      <div class="form-group"><label class="form-label">Height (cm)</label><div class="input-wrap"><span class="input-icon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><line x1="12" y1="2" x2="12" y2="22"/><path d="M17 5H9M17 10h-3M17 15H9M17 20h-3"/></svg></span><input class="form-input" id="obHeight" type="number" placeholder="e.g. 170"/></div></div>
    </div>
    <div style="margin-top:1.2rem">
      <label class="form-label" style="margin-bottom:.5rem;display:block">Sex</label>
      <div class="ob-radio-group">
        <input type="radio" name="sex" value="male" id="sexM" class="ob-radio" checked><label for="sexM" class="ob-radio-label">Male</label>
        <input type="radio" name="sex" value="female" id="sexF" class="ob-radio"><label for="sexF" class="ob-radio-label">Female</label>
      </div>
    </div>
    <div style="margin-top:1rem">
      <label class="form-label" style="margin-bottom:.5rem;display:block">Activity Level</label>
      <div class="ob-radio-group">
        <input type="radio" name="activity" value="sedentary" id="actS" class="ob-radio"><label for="actS" class="ob-radio-label">Sedentary</label>
        <input type="radio" name="activity" value="lightly_active" id="actL" class="ob-radio" checked><label for="actL" class="ob-radio-label">Lightly Active</label>
        <input type="radio" name="activity" value="moderately_active" id="actM" class="ob-radio"><label for="actM" class="ob-radio-label">Moderately Active</label>
        <input type="radio" name="activity" value="very_active" id="actV" class="ob-radio"><label for="actV" class="ob-radio-label">Very Active</label>
      </div>
    </div>`
  },
  {
    tag:'Step 2 of 5 &middot; Budget',
    title:'Your daily food<br><em>budget.</em>',
    sub:'How much can you spend on food per day? We\\'ll build meals within this limit.',
    html:`<div class="form-group"><label class="form-label">Daily Food Budget (in your local currency)</label><div class="input-wrap"><span class="input-icon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><line x1="12" y1="1" x2="12" y2="23"/><path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/></svg></span><input class="form-input" id="obBudget" type="number" placeholder="e.g. 300 (INR) or 15 (USD)"/></div></div>
    <p style="font-size:.65rem;color:var(--muted);margin-top:.5rem">Enter the amount in your local currency. Examples: 300 INR, 15 USD, 500 NGN</p>`
  },
  {
    tag:'Step 3 of 5 &middot; Diet',
    title:'What do you<br><em>not eat?</em>',
    sub:'Select all that apply. We\\'ll make sure your plan avoids these.',
    html:`<div style="margin-bottom:1rem">
      <label class="form-label" style="margin-bottom:.6rem;display:block">I don\\'t eat...</label>
      <div class="ob-radio-group" style="gap:.5rem">
        <input type="checkbox" id="dBeef" class="ob-radio" value="beef"><label for="dBeef" class="ob-radio-label">Beef</label>
        <input type="checkbox" id="dPork" class="ob-radio" value="pork"><label for="dPork" class="ob-radio-label">Pork</label>
        <input type="checkbox" id="dChicken" class="ob-radio" value="chicken"><label for="dChicken" class="ob-radio-label">Chicken</label>
        <input type="checkbox" id="dMutton" class="ob-radio" value="mutton"><label for="dMutton" class="ob-radio-label">Mutton / Goat</label>
        <input type="checkbox" id="dSeafood" class="ob-radio" value="seafood"><label for="dSeafood" class="ob-radio-label">Seafood / Fish</label>
        <input type="checkbox" id="dEggs" class="ob-radio" value="eggs"><label for="dEggs" class="ob-radio-label">Eggs</label>
        <input type="checkbox" id="dDairy" class="ob-radio" value="dairy"><label for="dDairy" class="ob-radio-label">Dairy</label>
      </div>
      <p style="font-size:.62rem;color:var(--muted);margin-top:.8rem">Leave all unchecked if you eat everything</p>
    </div>`
  },
  {
    tag:'Step 4 of 5 &middot; Allergies',
    title:'Any food<br><em>allergies?</em>',
    sub:'Select any allergens you need to avoid. We take this seriously.',
    html:`<div style="margin-bottom:1rem">
      <label class="form-label" style="margin-bottom:.6rem;display:block">I\\'m allergic to...</label>
      <div class="ob-radio-group" style="gap:.5rem">
        <input type="checkbox" id="aPeanut" class="ob-radio" value="peanut"><label for="aPeanut" class="ob-radio-label">Peanuts</label>
        <input type="checkbox" id="aTreenut" class="ob-radio" value="tree_nut"><label for="aTreenut" class="ob-radio-label">Tree Nuts</label>
        <input type="checkbox" id="aMilk" class="ob-radio" value="milk"><label for="aMilk" class="ob-radio-label">Milk / Lactose</label>
        <input type="checkbox" id="aGluten" class="ob-radio" value="gluten"><label for="aGluten" class="ob-radio-label">Gluten / Wheat</label>
        <input type="checkbox" id="aSoy" class="ob-radio" value="soy"><label for="aSoy" class="ob-radio-label">Soy</label>
        <input type="checkbox" id="aShellfish" class="ob-radio" value="shellfish"><label for="aShellfish" class="ob-radio-label">Shellfish</label>
        <input type="checkbox" id="aEgg" class="ob-radio" value="egg"><label for="aEgg" class="ob-radio-label">Eggs</label>
        <input type="checkbox" id="aSesame" class="ob-radio" value="sesame"><label for="aSesame" class="ob-radio-label">Sesame</label>
      </div>
      <p style="font-size:.62rem;color:var(--muted);margin-top:.8rem">Leave all unchecked if you have no allergies</p>
    </div>`
  },
  {
    tag:'Step 5 of 5 &middot; Country',
    title:'Where in the<br><em>world are you?</em>',
    sub:'Your plan uses locally available, culturally familiar ingredients so it actually sticks.',
    useCustomSelect:true
  }
];

'''
    content = content[:ss] + new_steps + "let curStep=0;" + content[se + len("let curStep=0;"):]
    print("  Replaced steps with 5-step onboarding (body, budget, diet, allergies, country)")

# 4. Replace collectStepData to handle new steps
old_collect = "function collectStepData(){"
cs_start = content.find(old_collect)
cs_end = content.find("\n}\n", cs_start) + 3
if cs_start > 0 and cs_end > cs_start:
    new_collect = '''function collectStepData(){
  if(curStep===0){
    obData.age=parseInt(document.getElementById('obAge')?.value)||28;
    obData.weight=parseFloat(document.getElementById('obWeight')?.value)||72;
    obData.height=parseFloat(document.getElementById('obHeight')?.value)||170;
    obData.sex=document.querySelector('input[name="sex"]:checked')?.value||'male';
    obData.activity=document.querySelector('input[name="activity"]:checked')?.value||'lightly_active';
  } else if(curStep===1){
    obData.dailyBudget=parseFloat(document.getElementById('obBudget')?.value)||0;
  } else if(curStep===2){
    obData.eats_beef=!document.getElementById('dBeef')?.checked;
    obData.eats_pork=!document.getElementById('dPork')?.checked;
    obData.eats_chicken=!document.getElementById('dChicken')?.checked;
    obData.eats_mutton=!document.getElementById('dMutton')?.checked;
    obData.eats_seafood=!document.getElementById('dSeafood')?.checked;
    obData.eats_eggs=!document.getElementById('dEggs')?.checked;
    const noMeat=!obData.eats_beef&&!obData.eats_pork&&!obData.eats_chicken&&!obData.eats_mutton&&!obData.eats_seafood;
    obData.dietary=[];
    if(noMeat&&!obData.eats_eggs) obData.dietary.push('VEGAN');
    else if(noMeat) obData.dietary.push('VEG');
    if(!obData.eats_pork) obData.dietary.push('HALAL');
  } else if(curStep===3){
    obData.allergens=[];
    document.querySelectorAll('#onboardCard input[type="checkbox"]:checked').forEach(cb=>{
      obData.allergens.push(cb.value);
    });
  } else if(curStep===4){
    obData.country=selectedCountry;
  }
}
'''
    content = content[:cs_start] + new_collect + content[cs_end:]
    print("  Replaced collectStepData for 5 steps")

# 5. Update finishOnboard to use new data structure
old_finish_line = "const r=obData.region||REGIONS.find(x=>x.iso2==='IN');"
new_finish_line = "const r=obData.country||COUNTRIES.find(x=>x.iso2==='IN');"
content = content.replace(old_finish_line, new_finish_line)

old_budget_calc = "const dailyBudget=((obData.income||45000)*(obData.foodPct||20)/100)/30;"
new_budget_calc = "const dailyBudget=obData.dailyBudget||300;"
content = content.replace(old_budget_calc, new_budget_calc)

# Fix region references
content = content.replace("r.iso2||'IN'", "r.iso2||'IN'")
content = content.replace("r.ppp||24.13", "r.ppp||24.13")
content = content.replace("r.curr||'INR'", "r.curr||'INR'")
content = content.replace("r.cont||'Asia'", "r.cont||'Asia'")
content = content.replace("r.eth||null", "null")
content = content.replace("region_label:r.label||'South India'", "region_label:r.name||'India'")

# 6. Update obData to include allergens and dailyBudget
content = content.replace(
    "const obData={age:null,weight:null,height:null,sex:'male',activity:'lightly_active',income:null,foodPct:null,region:null,dietary:[],eats_beef:true,eats_pork:true,eats_chicken:true,eats_mutton:true,eats_seafood:true,eats_eggs:true};",
    "const obData={age:null,weight:null,height:null,sex:'male',activity:'lightly_active',dailyBudget:null,country:null,dietary:[],allergens:[],eats_beef:true,eats_pork:true,eats_chicken:true,eats_mutton:true,eats_seafood:true,eats_eggs:true};"
)

# 7. Fix selectedRegion references to selectedCountry
content = content.replace("selectedRegion=item", "selectedCountry=c")
content = content.replace("selectedRegion", "selectedCountry")

with open(file_path, "w", encoding="utf-8") as f:
    f.write(content)

print("\nlogin.html fully updated!")
print("  1. Removed monthly income - now just daily food budget")
print("  2. Diet step uses checkboxes (multi-select)")
print("  3. Added allergies step (peanuts, gluten, dairy, etc.)")
print("  4. Country dropdown shows all 56 countries grouped by continent")
print("  5. Now 5 steps: Body > Budget > Diet > Allergies > Country")
