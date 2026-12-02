/* AIRonAIR public visit counter.
   No cookies, no identifiers, nothing personal is sent. Each page load adds 1 to a
   public "hits" tally; the first page of a browser session also adds 1 to "visits"
   (remembered only in this tab's sessionStorage, which the browser clears on close).
   Counts are kept by Abacus (abacus.jasoncameron.dev), a free public counting service.
   Totals are kept in data/stats.json and are not shown on the site for now. */
(function(){
  try{
    var h=location.hostname;
    if(h!=="aironair.net"&&h!=="www.aironair.net")return;   /* don't count previews */
    if(navigator.webdriver)return;                          /* skip automated browsers */
    var base="https://abacus.jasoncameron.dev/hit/aironair-net/";
    var opt={mode:"cors",credentials:"omit",cache:"no-store",keepalive:true};
    fetch(base+"hits",opt).catch(function(){});
    var seen=false;try{seen=sessionStorage.getItem("air-v")==="1";sessionStorage.setItem("air-v","1")}catch(e){}
    if(!seen)fetch(base+"visits",opt).catch(function(){});
  }catch(e){}
})();
