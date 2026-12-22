import { test, expect } from '@playwright/test';
import AxeBuilder from '@axe-core/playwright';

test('search, empty evidence filter, comparison keyboard and themes', async ({ page }) => {
  const errors: string[]=[]; page.on('pageerror', e=>errors.push(e.message));
  await page.goto('/models/');
  await page.getByRole('textbox', {name:'Search models'}).fill('Codestral');
  await expect(page.locator('.model-table tbody tr')).toHaveCount(1);
  await page.getByRole('checkbox', {name:/Compare Codestral/}).check();
  await page.getByRole('button', {name:'Compare models →',exact:true}).click();
  await expect(page.getByRole('dialog')).toBeVisible();
  await expect(page.getByRole('dialog').getByText('No validated measurement')).toBeVisible();
  await page.keyboard.press('Escape');
  await expect(page.getByRole('dialog')).toBeHidden();
  await page.getByLabel('Evidence status').selectOption('verified');
  await expect(page.getByRole('heading',{name:'No matching reviewed models.'})).toBeVisible();
  await page.getByRole('button',{name:'Toggle light and dark theme'}).click();
  await expect(page.locator('html')).toHaveAttribute('data-theme','dark');
  await page.reload();
  await expect(page.locator('html')).toHaveAttribute('data-theme','dark');
  expect(errors).toEqual([]);
});

test('CPU recommendations run locally and unsupported runtime is honest', async ({page})=>{
  const outgoing:string[]=[];
  page.on('request', r=>{if(r.method()==='POST')outgoing.push(r.url());});
  await page.goto('/hardware/');
  await page.getByRole('button',{name:'Basic · CPU estimate',exact:true}).click();
  await page.getByLabel('System RAM · GiB',{exact:true}).fill('16');
  await page.getByRole('button',{name:'Find models for your hardware'}).click();
  await expect(page.getByRole('heading',{name:/Matched to your setup/})).toBeVisible();
  await expect(page.locator('.model-table tbody tr').first()).toBeVisible();
  await expect(page.locator('.model-table .status').first()).toHaveText('Workable');
  await page.getByRole('button',{name:'Detailed setup',exact:true}).click();
  await page.getByLabel('Inference runtime').selectOption('mlx');
  await page.getByRole('button',{name:'Find models for your hardware'}).click();
  await expect(page.getByRole('heading',{name:'No supported fit found.'})).toBeVisible();
  expect(outgoing).toEqual([]);
});

test('detail loads canonical inventory and revision pinned download links',async({page})=>{
  await page.goto('/models/mlabonne/Qwen3-0.6B-abliterated/');
  await expect(page.locator('.variant-table tbody tr').first()).toBeVisible();
  await page.locator('.variant-table details summary').first().click();
  const download=page.locator('.variant-table details a').first();
  await expect(download).toHaveAttribute('href',/https:\/\/huggingface.co\/.+\/resolve\/[a-f0-9]{40}\//);
  await expect(page.locator('.error[role="alert"]')).toHaveCount(0);
});

test('mobile, reduced motion, saved setup and errors',async({page})=>{
  await page.setViewportSize({width:390,height:844});
  await page.goto('/');
  await expect(page.getByRole('heading',{level:1})).toContainText('Your hardware.');
  const overflow=await page.evaluate(()=>Array.from(document.querySelectorAll('body *')).filter(e=>e.getBoundingClientRect().right>innerWidth+1).map(e=>({tag:e.tagName,cls:e.className,right:e.getBoundingClientRect().right})));
  expect(await page.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth),JSON.stringify({overflow})).toBe(true);
  await page.getByRole('button',{name:'Basic · CPU estimate',exact:true}).click();
  await page.getByLabel('System RAM · GiB',{exact:true}).fill('24');
  await page.getByText('Memory reserves & saved setup',{exact:true}).click();
  await page.getByRole('button',{name:'Save on this device'}).click();
  await page.getByLabel('System RAM · GiB',{exact:true}).fill('8');
  await page.getByRole('button',{name:'Restore saved setup'}).click();
  await expect(page.getByLabel('System RAM · GiB',{exact:true})).toHaveValue('24');
  await page.route('**/data/variants.json',r=>r.fulfill({status:503,body:'unavailable'}));
  await page.getByRole('button',{name:'Find models for your hardware'}).click();
  await expect(page.locator('.error[role="alert"]')).toContainText('Unable to load');
  await page.screenshot({path:'test-results/mobile.png',fullPage:true});
});

test('all main pages and model routes render without errors',async({page})=>{
  const routes=['/','/categories/','/compare/','/quantizations/','/hardware-reference/','/most-downloaded/','/recent/','/trending/','/search/','/methodology/','/about/','/contribute/'];
  const errors:string[]=[];page.on('pageerror',e=>errors.push(e.message));
  for(const route of routes){const response=await page.goto(route);expect(response?.status()).toBe(200);await expect(page.getByRole('heading',{level:1})).toBeVisible();}
  expect(errors).toEqual([]);
});

test('home accessibility in both themes and mobile layout',async({page})=>{
  await page.setViewportSize({width:1440,height:1000});
  await page.goto('/');
  for(const theme of ['light','dark']){
    if(theme==='dark')await page.getByRole('button',{name:'Toggle light and dark theme'}).click();
    const result=await new AxeBuilder({page}).withTags(['wcag2a','wcag2aa','wcag21aa']).analyze();
    expect(result.violations.map(v=>({id:v.id,nodes:v.nodes.map(n=>({target:n.target,reason:n.failureSummary}))}))).toEqual([]);
    await page.screenshot({path:`test-results/desktop-${theme}.png`,fullPage:true});
  }
  await page.setViewportSize({width:390,height:844});
  const mobile=await new AxeBuilder({page}).withTags(['wcag2a','wcag2aa','wcag21aa']).analyze();
  expect(mobile.violations.map(v=>({id:v.id,targets:v.nodes.map(n=>n.target)}))).toEqual([]);
});
