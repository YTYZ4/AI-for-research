// SVG illustrations and the intersection of the production half planes.
export function surface(){
  function point(i,j){
    const u=i/15, v=j/15;
    const z=Math.exp(-2.6*((u-.24)**2+(v+.21)**2))-.52*Math.exp(-3*((u+.41)**2+(v-.3)**2));
    return [(170+77*(u-v)).toFixed(1),(84+19*(u+v)-66*z).toFixed(1)];
  }
  let lines='';
  for(let i=-15;i<=15;i++){
    for(const inverse of [false,true]){
      const pts=Array.from({length:31},(_,k)=>inverse?point(k-15,i):point(i,k-15));
      lines+='<polyline points="'+pts.join(' ')+'"/>';
    }
  }
  return '<svg aria-hidden="true" class="surface" viewBox="0 0 340 136"><defs><linearGradient id="wave"><stop stop-color="#8ab5eb"/><stop offset=".53" stop-color="#163767"/><stop offset="1" stop-color="#789dd4"/></linearGradient></defs><g fill="none" stroke="url(#wave)" stroke-width=".95">'+lines+'</g></svg>';
}

export function thumbnail(index){
  const plots=[
    '<path d="M4 32L4 13L28 6L44 32Z" fill="currentColor" opacity=".13" stroke="none"/><path d="M4 13L48 1M25 1L44 32M4 3V32H50"/><circle cx="28" cy="6" r="3" fill="currentColor"/>',
    '<path d="M6 20L20 6L43 10L33 30L6 20L43 10M20 6L33 30"/>'+[[6,20],[20,6],[43,10],[33,30]].map(([x,y])=>'<circle cx="'+x+'" cy="'+y+'" r="3.5" fill="white"/>').join(''),
    '<path d="M3 32C7 5 23 2 49 2"/>'+[[7,26],[12,12],[20,13],[25,4],[36,8],[45,4]].map(([x,y])=>'<circle cx="'+x+'" cy="'+y+'" r="1.3" fill="currentColor"/>').join('')
    ,'<path d="M4 3V32H49M5 28H16V22H27V14H38V6H49"/><circle cx="27" cy="14" r="3" fill="currentColor"/>'
  ];
  return '<svg width="52" height="36" aria-hidden="true" viewBox="0 0 52 36" stroke="currentColor" fill="none" stroke-width="1.6" stroke-linejoin="round">'+plots[index]+'</svg>';
}

export function plot(p,r){
  const constraints=[[2,1,p.hours,'#285997'],[1,2,p.raw,'#b37a26']];
  if(p.cap!==null)constraints.push([1,0,p.cap,'#985ba5']);
  const max=Math.max(50,Math.ceil(Math.max(Math.min(p.hours/2,p.raw),Math.min(p.hours,p.raw/2))/10)*10+10);
  const x=a=>44+a*405/max, y=b=>270-b*245/max;
  let poly=[[0,0],[max,0],[max,max],[0,max]];
  let grid='',lines='';
  for(let n=0;n<=max;n+=max>70?20:10){
    grid+='<path d="M'+x(n)+' 25V270M44 '+y(n)+'H449" stroke="#e2e9f3"/>'+
          '<text x="'+x(n)+'" y="291" text-anchor="middle">'+n+'</text>'+
          '<text x="34" y="'+(y(n)+4)+'" text-anchor="end">'+n+'</text>';
  }
  for(const [a,b,c,color] of constraints){
    const out=[];
    for(let j=0;j<poly.length;j++){
      const [u,v]=poly[j], [s,t]=poly[(j+1)%poly.length];
      const d=a*u+b*v-c, e=a*s+b*t-c;
      if(d<=0)out.push([u,v]);
      if((d>0)!==(e>0))out.push([u+(s-u)*d/(d-e),v+(t-v)*d/(d-e)]);
    }
    poly=out;
    lines+='<path d="M'+x(c/a)+' 270 L'+(b?x(0):x(c/a))+' '+(b?y(c/b):y(max))+'" stroke="'+color+'" stroke-width="2"/>';
  }
  const px=x(r.A),py=y(r.B),lx=Math.max(47,Math.min(350,px-46)),ly=py<63?py+12:py-41;
  return `<svg class="plot" role="img" aria-label="可行域与整数最优点 A 等于 ${r.A}，B 等于 ${r.B}" viewBox="0 0 480 319">
  <defs><clipPath id="bounds"><rect x="43" width="407" y="24" height="247"/></clipPath></defs>
  <g font-size="14" fill="#506686">${grid}<text x="13" y="16">B（件）</text><text x="410" y="313">A（件）</text></g>
  <g clip-path="url(#bounds)"><polygon fill="#4a89d9" fill-opacity=".36" points="${poly.map(([u,v])=>[x(u),y(v)]).join(' ')}"/>${lines}</g>
  <path d="M44 25V270H449" stroke="#8297b5" fill="none"/>
  <circle cx="${px}" cy="${py}" r="6" fill="#152f59" stroke="white" stroke-width="2"/>
  <rect x="${lx}" y="${ly}" width="92" height="29" rx="8" fill="#152f59"/>
  <text x="${lx+46}" y="${ly+20}" fill="white" font-size="15" text-anchor="middle">(${r.A}, ${r.B})</text></svg>`;
}
