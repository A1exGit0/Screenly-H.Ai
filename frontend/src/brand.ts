// Display settings only. No account data or application rules.
export const brand = {name:'Screenly-H.Ai', company:'', logo:'/morgen.svg', ink:'#123d49', sun:'#ffb332'};
document.documentElement.style.setProperty('--ink',brand.ink);
document.documentElement.style.setProperty('--sun',brand.sun);
document.title = [brand.company,brand.name,'Stellenprofile'].filter(Boolean).join(' · ');
const icon=document.createElement('link');
icon.rel='icon';
icon.href=brand.logo;
document.head.append(icon);
