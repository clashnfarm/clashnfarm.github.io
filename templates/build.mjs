import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
process.chdir(fileURLToPath(new URL('../',import.meta.url)));
const read=name=>JSON.parse(fs.readFileSync('data/'+name+'.json','utf8'));
const {categories,videos,playlists}=read('videos'), site=read('site');
const base='https://clashnfarm.github.io/', youtube='https://www.youtube.com/@ClashNFarm';
const profiles={YouTube:youtube,Instagram:'https://www.instagram.com/clashnfarm/',Twitch:'https://www.twitch.tv/clashnfarm',Discord:'https://discord.gg/xXCB5hD6Wd'};
const social=Object.entries(profiles).map(([label,url])=>`<a href="${url}">${label}</a>`).join(' ');
const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const disclaimer='This material is unofficial and is not endorsed by Supercell. For more information, see Supercell\'s Fan Content Policy: <a href="https://supercell.com/en/fan-content-policy/">https://supercell.com/en/fan-content-policy/</a>';
const ids=new Set();
for(const v of videos){
 if(!/^[a-zA-Z0-9_-]{11}$/.test(v.id)||ids.has(v.id)||!categories.includes(v.category)||!v.title?.trim()) throw Error('Invalid or duplicate record in videos.json');
 ids.add(v.id);
}
const thumb=v=>'https://i.ytimg.com/vi/'+v.id+'/hqdefault.jpg';
const activeCategories=categories.filter(c=>videos.some(v=>v.category===c));
const playlistIds=new Set(playlists.map(p=>p.id));
const watch=v=>'https://www.youtube.com/watch?v='+v.id+(playlistIds.has(v.playlistId)?'&list='+encodeURIComponent(v.playlistId):'');
const cards=list=>list.map(v=>`<article class="card" data-category="${esc(v.category)}"><a class="thumb-link" aria-label="Watch ${esc(v.title)} on YouTube" href="${esc(watch(v))}"><img src="${thumb(v)}" width="480" height="360" alt="" loading="lazy"></a><small>${esc(v.category)}</small>${v.uploadDate?`<time datetime="${esc(v.uploadDate)}">${new Intl.DateTimeFormat("en",{dateStyle:"medium",timeZone:"UTC"}).format(new Date(v.uploadDate))}</time>`: ''}<h3>${esc(v.title)}</h3>${v.description?`<p>${esc(v.description)}</p>`:''}<a class="button" href="${esc(watch(v))}">Watch on YouTube</a></article>`).join('');
const channel=`<a data-channel class="button" href="${youtube}">Browse the YouTube channel</a>`;
const featured=videos.filter(v=>v.featured===true);
const latest=videos.filter(v=>v.uploadDate).sort((a,b)=>Date.parse(b.uploadDate)-Date.parse(a.uploadDate)).slice(0,3);
const latestSection=latest.length?`<section><h2>Latest videos</h2><div class="grid">${cards(latest)}</div></section>`:'';
const playlistSection=`<section><h2>Hay Day playlists</h2><ul class="playlists">${playlists.map(p=>`<li><a href="https://www.youtube.com/playlist?list=${encodeURIComponent(p.id)}">${esc(p.title)}</a></li>`).join('')}</ul></section>`;
const nav={Home:'',Videos:'videos/',About:'about/',Contact:'contact/'};
const person={'@type':'Person','@id':base+'#creator',name:'Ani',alternateName:'ClashNFarm',url:base+'about/',sameAs:Object.values(profiles)};
const website={'@type':'WebSite','@id':base+'#website',url:base,name:'ClashNFarm',publisher:{'@id':person['@id']},creator:{'@id':person['@id']}};
function page(label,title,description,body,listed=[]){
 const missing=label==='404', route=missing?'404.html':nav[label], prefix=missing?'/':route?'../':'./';
 const url=base+route;
 const entity={'@type':label==='About'?'ProfilePage':'WebPage',name:title,description,url,isPartOf:{'@id':website['@id']}};
 if(label==='About')entity.mainEntity={'@id':person['@id']};
 const graph=[entity,website,person];
 if(route)graph.push({'@type':'BreadcrumbList',itemListElement:[['Home',base],[missing?'Page not found':label,url]].map(([name,item],i)=>({'@type':'ListItem',position:i+1,name,item}))});
 for(const v of listed.filter(v=>v.uploadDate)){graph.push({'@type':'VideoObject',name:v.title,description:v.description||v.title,thumbnailUrl:thumb(v),uploadDate:v.uploadDate,url:watch(v),embedUrl:"https://www.youtube.com/embed/"+v.id,creator:{'@id':person['@id']}});}
 const logo=site.logo?`<img class="logo" src="${prefix+esc(site.logo)}" alt="">`:'';
 const image=site.shareImage?new URL(site.shareImage,base).href:listed.length?thumb(listed[0]):'';
 const file=missing?route:route+'index.html';
 fs.mkdirSync(path.dirname(file),{recursive:true});
 fs.writeFileSync(file,`<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>${esc(title)}</title><meta name="description" content="${esc(description)}">${missing?'<meta name="robots" content="noindex,follow">':`<link rel="canonical" href="${url}">`}<meta property="og:type" content="website"><meta property="og:site_name" content="ClashNFarm"><meta property="og:title" content="${esc(title)}"><meta property="og:description" content="${esc(description)}"><meta property="og:url" content="${url}"><meta name="twitter:card" content="${image?'summary_large_image':'summary'}">${image?`<meta property="og:image" content="${esc(image)}">`:''}${label==='Home'&&site.searchConsoleToken?`<meta name="google-site-verification" content="${esc(site.searchConsoleToken)}">`:''}<link rel="icon" href="${prefix+esc(site.logo||'assets/favicon.svg')}"><link rel="stylesheet" href="${prefix}assets/site.css">${label==='Videos'?'<script defer src="../assets/site.js"></script>':''}<script type="application/ld+json">${JSON.stringify({'@context':'https://schema.org','@graph':graph}).replaceAll('<','\\u003c')}</script></head><body><a class="skip" href="#main">Skip to content</a><header><a class="brand" href="${prefix}">${logo}Clash<span>N</span>Farm</a><nav aria-label="Main">${Object.entries(nav).map(([name,r])=>`<a href="${prefix+r}" ${label===name?'aria-current="page"':''}>${name}</a>`).join('')}</nav></header><main id="main">${body}</main><footer><div><strong>ClashNFarm</strong><div class="social">${social}</div><p>${disclaimer}</p></div></footer></body></html>`);
}
page('Home','ClashNFarm – Hay Day Creator & Videos','Meet Ani of ClashNFarm and watch independent Hay Day videos, from coin making to livestreams.',`<section class="hero"><img class="channel-banner" src="${esc(site.banner)}" alt="ClashNFarm YouTube channel banner"><div class="hero-copy"><small>Hay Day creator · India</small><h1>Clash<span>N</span>Farm</h1><p class="slogan">We don't play randomly,<br>we play smartly!</p><p>I’m Ani, a Supercell Verified Creator sharing Hay Day videos from my farm in India.</p><div class="actions"><a class="button gold" href="${youtube}?sub_confirmation=1">Subscribe on YouTube</a><a href="./videos/">Explore videos</a></div></div></section><section><h2>Featured videos</h2>${featured.length?`<div class="grid">${cards(featured)}</div>`:channel}</section>${latestSection}`,[...new Set([...featured,...latest])]);
page('Videos','Hay Day Videos | ClashNFarm','Browse Ani’s Hay Day videos by topic or search for a video from ClashNFarm.',`<h1>Hay Day videos</h1><div id="filters" hidden><label>Search videos<input type="search" id="query"></label><label>Category<select id="category"><option value="">All categories</option>${activeCategories.map(c=>`<option>${esc(c)}</option>`).join('')}</select></label></div><p id="result" role="status"></p><div class="grid">${cards(videos)}</div>${channel}${playlistSection}`,videos);
page('About','About Ani | ClashNFarm','Meet Ani, the independent Hay Day creator from India behind the ClashNFarm channel.',`<small>Behind ClashNFarm</small><h1>Meet Ani</h1><p class="lead">I’m Ani, an independent Hay Day content creator from India and a Supercell Verified Creator.</p><p>On my farm, the next decision might be what to sell, what to save for a barn upgrade, or which Derby task to take. I make videos about those choices so you can put the ideas to work on your own farm.</p><p>You’ll find coin and XP guides, baby farm strategies, event coverage and livestreams on my channel. Come farm along on YouTube or join the conversation on Discord.</p><div class="social">${social}</div><h2>Fan content</h2><p>${disclaimer}</p>`);
page('Contact','Contact Ani | ClashNFarm','Contact ClashNFarm for business enquiries or connect with Ani’s Hay Day community.',`<h1>Contact Ani</h1><h2>Business enquiries</h2><a href="mailto:clashnfarmbusiness@gmail.com">clashnfarmbusiness@gmail.com</a><h2>Community</h2><div class="social">${social}</div>`);
page('404','Page not found | ClashNFarm','Return to ClashNFarm to browse Hay Day videos.', '<h1>Page not found</h1><a class="button" href="/">Return home</a>');
fs.writeFileSync('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+Object.values(nav).map(r=>'<url><loc>'+base+r+'</loc></url>').join('')+'</urlset>');
