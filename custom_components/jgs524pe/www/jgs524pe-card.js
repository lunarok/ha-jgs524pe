var W=globalThis,q=W.ShadowRoot&&(W.ShadyCSS===void 0||W.ShadyCSS.nativeShadow)&&"adoptedStyleSheets"in Document.prototype&&"replace"in CSSStyleSheet.prototype,Q=Symbol(),bt=new WeakMap,j=class{constructor(t,e,s){if(this._$cssResult$=!0,s!==Q)throw Error("CSSResult is not constructable. Use `unsafeCSS` or `css` instead.");this.cssText=t,this.t=e}get styleSheet(){let t=this.o,e=this.t;if(q&&t===void 0){let s=e!==void 0&&e.length===1;s&&(t=bt.get(e)),t===void 0&&((this.o=t=new CSSStyleSheet).replaceSync(this.cssText),s&&bt.set(e,t))}return t}toString(){return this.cssText}},vt=r=>new j(typeof r=="string"?r:r+"",void 0,Q),N=(r,...t)=>{let e=r.length===1?r[0]:t.reduce((s,i,o)=>s+(n=>{if(n._$cssResult$===!0)return n.cssText;if(typeof n=="number")return n;throw Error("Value passed to 'css' function must be a 'css' function result: "+n+". Use 'unsafeCSS' to pass non-literal values, but take care to ensure page security.")})(i)+r[o+1],r[0]);return new j(e,r,Q)},yt=(r,t)=>{if(q)r.adoptedStyleSheets=t.map(e=>e instanceof CSSStyleSheet?e:e.styleSheet);else for(let e of t){let s=document.createElement("style"),i=W.litNonce;i!==void 0&&s.setAttribute("nonce",i),s.textContent=e.cssText,r.appendChild(s)}},tt=q?r=>r:r=>r instanceof CSSStyleSheet?(t=>{let e="";for(let s of t.cssRules)e+=s.cssText;return vt(e)})(r):r;var{is:Kt,defineProperty:Vt,getOwnPropertyDescriptor:Bt,getOwnPropertyNames:Ft,getOwnPropertySymbols:Gt,getPrototypeOf:Wt}=Object,J=globalThis,xt=J.trustedTypes,qt=xt?xt.emptyScript:"",Jt=J.reactiveElementPolyfillSupport,D=(r,t)=>r,et={toAttribute(r,t){switch(t){case Boolean:r=r?qt:null;break;case Object:case Array:r=r==null?r:JSON.stringify(r)}return r},fromAttribute(r,t){let e=r;switch(t){case Boolean:e=r!==null;break;case Number:e=r===null?null:Number(r);break;case Object:case Array:try{e=JSON.parse(r)}catch{e=null}}return e}},At=(r,t)=>!Kt(r,t),wt={attribute:!0,type:String,converter:et,reflect:!1,useDefault:!1,hasChanged:At};Symbol.metadata??=Symbol("metadata"),J.litPropertyMetadata??=new WeakMap;var y=class extends HTMLElement{static addInitializer(t){this._$Ei(),(this.l??=[]).push(t)}static get observedAttributes(){return this.finalize(),this._$Eh&&[...this._$Eh.keys()]}static createProperty(t,e=wt){if(e.state&&(e.attribute=!1),this._$Ei(),this.prototype.hasOwnProperty(t)&&((e=Object.create(e)).wrapped=!0),this.elementProperties.set(t,e),!e.noAccessor){let s=Symbol(),i=this.getPropertyDescriptor(t,s,e);i!==void 0&&Vt(this.prototype,t,i)}}static getPropertyDescriptor(t,e,s){let{get:i,set:o}=Bt(this.prototype,t)??{get(){return this[e]},set(n){this[e]=n}};return{get:i,set(n){let p=i?.call(this);o?.call(this,n),this.requestUpdate(t,p,s)},configurable:!0,enumerable:!0}}static getPropertyOptions(t){return this.elementProperties.get(t)??wt}static _$Ei(){if(this.hasOwnProperty(D("elementProperties")))return;let t=Wt(this);t.finalize(),t.l!==void 0&&(this.l=[...t.l]),this.elementProperties=new Map(t.elementProperties)}static finalize(){if(this.hasOwnProperty(D("finalized")))return;if(this.finalized=!0,this._$Ei(),this.hasOwnProperty(D("properties"))){let e=this.properties,s=[...Ft(e),...Gt(e)];for(let i of s)this.createProperty(i,e[i])}let t=this[Symbol.metadata];if(t!==null){let e=litPropertyMetadata.get(t);if(e!==void 0)for(let[s,i]of e)this.elementProperties.set(s,i)}this._$Eh=new Map;for(let[e,s]of this.elementProperties){let i=this._$Eu(e,s);i!==void 0&&this._$Eh.set(i,e)}this.elementStyles=this.finalizeStyles(this.styles)}static finalizeStyles(t){let e=[];if(Array.isArray(t)){let s=new Set(t.flat(1/0).reverse());for(let i of s)e.unshift(tt(i))}else t!==void 0&&e.push(tt(t));return e}static _$Eu(t,e){let s=e.attribute;return s===!1?void 0:typeof s=="string"?s:typeof t=="string"?t.toLowerCase():void 0}constructor(){super(),this._$Ep=void 0,this.isUpdatePending=!1,this.hasUpdated=!1,this._$Em=null,this._$Ev()}_$Ev(){this._$ES=new Promise(t=>this.enableUpdating=t),this._$AL=new Map,this._$E_(),this.requestUpdate(),this.constructor.l?.forEach(t=>t(this))}addController(t){(this._$EO??=new Set).add(t),this.renderRoot!==void 0&&this.isConnected&&t.hostConnected?.()}removeController(t){this._$EO?.delete(t)}_$E_(){let t=new Map,e=this.constructor.elementProperties;for(let s of e.keys())this.hasOwnProperty(s)&&(t.set(s,this[s]),delete this[s]);t.size>0&&(this._$Ep=t)}createRenderRoot(){let t=this.shadowRoot??this.attachShadow(this.constructor.shadowRootOptions);return yt(t,this.constructor.elementStyles),t}connectedCallback(){this.renderRoot??=this.createRenderRoot(),this.enableUpdating(!0),this._$EO?.forEach(t=>t.hostConnected?.())}enableUpdating(t){}disconnectedCallback(){this._$EO?.forEach(t=>t.hostDisconnected?.())}attributeChangedCallback(t,e,s){this._$AK(t,s)}_$ET(t,e){let s=this.constructor.elementProperties.get(t),i=this.constructor._$Eu(t,s);if(i!==void 0&&s.reflect===!0){let o=(s.converter?.toAttribute!==void 0?s.converter:et).toAttribute(e,s.type);this._$Em=t,o==null?this.removeAttribute(i):this.setAttribute(i,o),this._$Em=null}}_$AK(t,e){let s=this.constructor,i=s._$Eh.get(t);if(i!==void 0&&this._$Em!==i){let o=s.getPropertyOptions(i),n=typeof o.converter=="function"?{fromAttribute:o.converter}:o.converter?.fromAttribute!==void 0?o.converter:et;this._$Em=i;let p=n.fromAttribute(e,o.type);this[i]=p??this._$Ej?.get(i)??p,this._$Em=null}}requestUpdate(t,e,s,i=!1,o){if(t!==void 0){let n=this.constructor;if(i===!1&&(o=this[t]),s??=n.getPropertyOptions(t),!((s.hasChanged??At)(o,e)||s.useDefault&&s.reflect&&o===this._$Ej?.get(t)&&!this.hasAttribute(n._$Eu(t,s))))return;this.C(t,e,s)}this.isUpdatePending===!1&&(this._$ES=this._$EP())}C(t,e,{useDefault:s,reflect:i,wrapped:o},n){s&&!(this._$Ej??=new Map).has(t)&&(this._$Ej.set(t,n??e??this[t]),o!==!0||n!==void 0)||(this._$AL.has(t)||(this.hasUpdated||s||(e=void 0),this._$AL.set(t,e)),i===!0&&this._$Em!==t&&(this._$Eq??=new Set).add(t))}async _$EP(){this.isUpdatePending=!0;try{await this._$ES}catch(e){Promise.reject(e)}let t=this.scheduleUpdate();return t!=null&&await t,!this.isUpdatePending}scheduleUpdate(){return this.performUpdate()}performUpdate(){if(!this.isUpdatePending)return;if(!this.hasUpdated){if(this.renderRoot??=this.createRenderRoot(),this._$Ep){for(let[i,o]of this._$Ep)this[i]=o;this._$Ep=void 0}let s=this.constructor.elementProperties;if(s.size>0)for(let[i,o]of s){let{wrapped:n}=o,p=this[i];n!==!0||this._$AL.has(i)||p===void 0||this.C(i,void 0,o,p)}}let t=!1,e=this._$AL;try{t=this.shouldUpdate(e),t?(this.willUpdate(e),this._$EO?.forEach(s=>s.hostUpdate?.()),this.update(e)):this._$EM()}catch(s){throw t=!1,this._$EM(),s}t&&this._$AE(e)}willUpdate(t){}_$AE(t){this._$EO?.forEach(e=>e.hostUpdated?.()),this.hasUpdated||(this.hasUpdated=!0,this.firstUpdated(t)),this.updated(t)}_$EM(){this._$AL=new Map,this.isUpdatePending=!1}get updateComplete(){return this.getUpdateComplete()}getUpdateComplete(){return this._$ES}shouldUpdate(t){return!0}update(t){this._$Eq&&=this._$Eq.forEach(e=>this._$ET(e,this[e])),this._$EM()}updated(t){}firstUpdated(t){}};y.elementStyles=[],y.shadowRootOptions={mode:"open"},y[D("elementProperties")]=new Map,y[D("finalized")]=new Map,Jt?.({ReactiveElement:y}),(J.reactiveElementVersions??=[]).push("2.1.2");var ct=globalThis,St=r=>r,X=ct.trustedTypes,Et=X?X.createPolicy("lit-html",{createHTML:r=>r}):void 0,Mt="$lit$",w=`lit$${Math.random().toFixed(9).slice(2)}$`,Ht="?"+w,Xt=`<${Ht}>`,k=document,U=()=>k.createComment(""),L=r=>r===null||typeof r!="object"&&typeof r!="function",lt=Array.isArray,Yt=r=>lt(r)||typeof r?.[Symbol.iterator]=="function",st=`[ 	
\f\r]`,O=/<(?:(!--|\/[^a-zA-Z])|(\/?[a-zA-Z][^>\s]*)|(\/?$))/g,kt=/-->/g,Ct=/>/g,S=RegExp(`>|${st}(?:([^\\s"'>=/]+)(${st}*=${st}*(?:[^ 	
\f\r"'\`<>=]|("|')|))|$)`,"g"),Pt=/'/g,Rt=/"/g,jt=/^(?:script|style|textarea|title)$/i,dt=r=>(t,...e)=>({_$litType$:r,strings:t,values:e}),d=dt(1),K=dt(2),me=dt(3),C=Symbol.for("lit-noChange"),c=Symbol.for("lit-nothing"),Tt=new WeakMap,E=k.createTreeWalker(k,129);function Nt(r,t){if(!lt(r)||!r.hasOwnProperty("raw"))throw Error("invalid template strings array");return Et!==void 0?Et.createHTML(t):t}var Zt=(r,t)=>{let e=r.length-1,s=[],i,o=t===2?"<svg>":t===3?"<math>":"",n=O;for(let p=0;p<e;p++){let a=r[p],u,f,h=-1,g=0;for(;g<a.length&&(n.lastIndex=g,f=n.exec(a),f!==null);)g=n.lastIndex,n===O?f[1]==="!--"?n=kt:f[1]!==void 0?n=Ct:f[2]!==void 0?(jt.test(f[2])&&(i=RegExp("</"+f[2],"g")),n=S):f[3]!==void 0&&(n=S):n===S?f[0]===">"?(n=i??O,h=-1):f[1]===void 0?h=-2:(h=n.lastIndex-f[2].length,u=f[1],n=f[3]===void 0?S:f[3]==='"'?Rt:Pt):n===Rt||n===Pt?n=S:n===kt||n===Ct?n=O:(n=S,i=void 0);let m=n===S&&r[p+1].startsWith("/>")?" ":"";o+=n===O?a+Xt:h>=0?(s.push(u),a.slice(0,h)+Mt+a.slice(h)+w+m):a+w+(h===-2?p:m)}return[Nt(r,o+(r[e]||"<?>")+(t===2?"</svg>":t===3?"</math>":"")),s]},z=class r{constructor({strings:t,_$litType$:e},s){let i;this.parts=[];let o=0,n=0,p=t.length-1,a=this.parts,[u,f]=Zt(t,e);if(this.el=r.createElement(u,s),E.currentNode=this.el.content,e===2||e===3){let h=this.el.content.firstChild;h.replaceWith(...h.childNodes)}for(;(i=E.nextNode())!==null&&a.length<p;){if(i.nodeType===1){if(i.hasAttributes())for(let h of i.getAttributeNames())if(h.endsWith(Mt)){let g=f[n++],m=i.getAttribute(h).split(w),R=/([.?@])?(.*)/.exec(g);a.push({type:1,index:o,name:R[2],strings:m,ctor:R[1]==="."?rt:R[1]==="?"?ot:R[1]==="@"?nt:H}),i.removeAttribute(h)}else h.startsWith(w)&&(a.push({type:6,index:o}),i.removeAttribute(h));if(jt.test(i.tagName)){let h=i.textContent.split(w),g=h.length-1;if(g>0){i.textContent=X?X.emptyScript:"";for(let m=0;m<g;m++)i.append(h[m],U()),E.nextNode(),a.push({type:2,index:++o});i.append(h[g],U())}}}else if(i.nodeType===8)if(i.data===Ht)a.push({type:2,index:o});else{let h=-1;for(;(h=i.data.indexOf(w,h+1))!==-1;)a.push({type:7,index:o}),h+=w.length-1}o++}}static createElement(t,e){let s=k.createElement("template");return s.innerHTML=t,s}};function M(r,t,e=r,s){if(t===C)return t;let i=s!==void 0?e._$Co?.[s]:e._$Cl,o=L(t)?void 0:t._$litDirective$;return i?.constructor!==o&&(i?._$AO?.(!1),o===void 0?i=void 0:(i=new o(r),i._$AT(r,e,s)),s!==void 0?(e._$Co??=[])[s]=i:e._$Cl=i),i!==void 0&&(t=M(r,i._$AS(r,t.values),i,s)),t}var it=class{constructor(t,e){this._$AV=[],this._$AN=void 0,this._$AD=t,this._$AM=e}get parentNode(){return this._$AM.parentNode}get _$AU(){return this._$AM._$AU}u(t){let{el:{content:e},parts:s}=this._$AD,i=(t?.creationScope??k).importNode(e,!0);E.currentNode=i;let o=E.nextNode(),n=0,p=0,a=s[0];for(;a!==void 0;){if(n===a.index){let u;a.type===2?u=new I(o,o.nextSibling,this,t):a.type===1?u=new a.ctor(o,a.name,a.strings,this,t):a.type===6&&(u=new at(o,this,t)),this._$AV.push(u),a=s[++p]}n!==a?.index&&(o=E.nextNode(),n++)}return E.currentNode=k,i}p(t){let e=0;for(let s of this._$AV)s!==void 0&&(s.strings!==void 0?(s._$AI(t,s,e),e+=s.strings.length-2):s._$AI(t[e])),e++}},I=class r{get _$AU(){return this._$AM?._$AU??this._$Cv}constructor(t,e,s,i){this.type=2,this._$AH=c,this._$AN=void 0,this._$AA=t,this._$AB=e,this._$AM=s,this.options=i,this._$Cv=i?.isConnected??!0}get parentNode(){let t=this._$AA.parentNode,e=this._$AM;return e!==void 0&&t?.nodeType===11&&(t=e.parentNode),t}get startNode(){return this._$AA}get endNode(){return this._$AB}_$AI(t,e=this){t=M(this,t,e),L(t)?t===c||t==null||t===""?(this._$AH!==c&&this._$AR(),this._$AH=c):t!==this._$AH&&t!==C&&this._(t):t._$litType$!==void 0?this.$(t):t.nodeType!==void 0?this.T(t):Yt(t)?this.k(t):this._(t)}O(t){return this._$AA.parentNode.insertBefore(t,this._$AB)}T(t){this._$AH!==t&&(this._$AR(),this._$AH=this.O(t))}_(t){this._$AH!==c&&L(this._$AH)?this._$AA.nextSibling.data=t:this.T(k.createTextNode(t)),this._$AH=t}$(t){let{values:e,_$litType$:s}=t,i=typeof s=="number"?this._$AC(t):(s.el===void 0&&(s.el=z.createElement(Nt(s.h,s.h[0]),this.options)),s);if(this._$AH?._$AD===i)this._$AH.p(e);else{let o=new it(i,this),n=o.u(this.options);o.p(e),this.T(n),this._$AH=o}}_$AC(t){let e=Tt.get(t.strings);return e===void 0&&Tt.set(t.strings,e=new z(t)),e}k(t){lt(this._$AH)||(this._$AH=[],this._$AR());let e=this._$AH,s,i=0;for(let o of t)i===e.length?e.push(s=new r(this.O(U()),this.O(U()),this,this.options)):s=e[i],s._$AI(o),i++;i<e.length&&(this._$AR(s&&s._$AB.nextSibling,i),e.length=i)}_$AR(t=this._$AA.nextSibling,e){for(this._$AP?.(!1,!0,e);t!==this._$AB;){let s=St(t).nextSibling;St(t).remove(),t=s}}setConnected(t){this._$AM===void 0&&(this._$Cv=t,this._$AP?.(t))}},H=class{get tagName(){return this.element.tagName}get _$AU(){return this._$AM._$AU}constructor(t,e,s,i,o){this.type=1,this._$AH=c,this._$AN=void 0,this.element=t,this.name=e,this._$AM=i,this.options=o,s.length>2||s[0]!==""||s[1]!==""?(this._$AH=Array(s.length-1).fill(new String),this.strings=s):this._$AH=c}_$AI(t,e=this,s,i){let o=this.strings,n=!1;if(o===void 0)t=M(this,t,e,0),n=!L(t)||t!==this._$AH&&t!==C,n&&(this._$AH=t);else{let p=t,a,u;for(t=o[0],a=0;a<o.length-1;a++)u=M(this,p[s+a],e,a),u===C&&(u=this._$AH[a]),n||=!L(u)||u!==this._$AH[a],u===c?t=c:t!==c&&(t+=(u??"")+o[a+1]),this._$AH[a]=u}n&&!i&&this.j(t)}j(t){t===c?this.element.removeAttribute(this.name):this.element.setAttribute(this.name,t??"")}},rt=class extends H{constructor(){super(...arguments),this.type=3}j(t){this.element[this.name]=t===c?void 0:t}},ot=class extends H{constructor(){super(...arguments),this.type=4}j(t){this.element.toggleAttribute(this.name,!!t&&t!==c)}},nt=class extends H{constructor(t,e,s,i,o){super(t,e,s,i,o),this.type=5}_$AI(t,e=this){if((t=M(this,t,e,0)??c)===C)return;let s=this._$AH,i=t===c&&s!==c||t.capture!==s.capture||t.once!==s.once||t.passive!==s.passive,o=t!==c&&(s===c||i);i&&this.element.removeEventListener(this.name,this,s),o&&this.element.addEventListener(this.name,this,t),this._$AH=t}handleEvent(t){typeof this._$AH=="function"?this._$AH.call(this.options?.host??this.element,t):this._$AH.handleEvent(t)}},at=class{constructor(t,e,s){this.element=t,this.type=6,this._$AN=void 0,this._$AM=e,this.options=s}get _$AU(){return this._$AM._$AU}_$AI(t){M(this,t)}};var Qt=ct.litHtmlPolyfillSupport;Qt?.(z,I),(ct.litHtmlVersions??=[]).push("3.3.3");var Dt=(r,t,e)=>{let s=e?.renderBefore??t,i=s._$litPart$;if(i===void 0){let o=e?.renderBefore??null;s._$litPart$=i=new I(t.insertBefore(U(),o),o,void 0,e??{})}return i._$AI(r),i};var pt=globalThis,v=class extends y{constructor(){super(...arguments),this.renderOptions={host:this},this._$Do=void 0}createRenderRoot(){let t=super.createRenderRoot();return this.renderOptions.renderBefore??=t.firstChild,t}update(t){let e=this.render();this.hasUpdated||(this.renderOptions.isConnected=this.isConnected),super.update(t),this._$Do=Dt(e,this.renderRoot,this.renderOptions)}connectedCallback(){super.connectedCallback(),this._$Do?.setConnected(!0)}disconnectedCallback(){super.disconnectedCallback(),this._$Do?.setConnected(!1)}render(){return C}};v._$litElement$=!0,v.finalized=!0,pt.litElementHydrateSupport?.({LitElement:v});var te=pt.litElementPolyfillSupport;te?.({LitElement:v});(pt.litElementVersions??=[]).push("4.2.2");var Ot={"card.name":"Netgear JGS524PE","card.description":"Front panel, port list and traffic of a Netgear JGS524PE switch.","error.no_entry":"No Netgear JGS524PE switch found. Add the integration first.","error.not_loaded":"The switch is not loaded. Check the integration.","error.not_found":"Unknown switch. Choose it again in the card options.","error.generic":"Error: {error}","status.offline":"Switch unreachable, last data shown","state.ok":"Normal","state.slow":"Slower than expected","state.missing":"Expected device without link","state.empty":"Nothing connected","state.disabled":"Port disabled","state.unknown":"Unknown","port.port":"Port","port.name":"Device","port.link":"Link","port.speed":"Speed","port.expected":"Expected","port.setting":"Setting","port.crc":"CRC errors","port.rx":"Received","port.tx":"Sent","port.poe":"PoE","port.protected":"Protected port: it cannot be disabled from Home Assistant.","port.no_link":"No link","action.disable":"Disable","action.enable":"Enable","action.confirm_disable":"Disable port {port}?","action.confirm_enable":"Enable port {port}?","action.cancel":"Cancel","action.close":"Close","action.details":"Details","traffic.title":"Traffic (24 h)","traffic.missing":'Enable the "Total rate" sensor of port {port} to see its traffic.',"traffic.empty":"No traffic data yet.","editor.entry":"Switch","editor.title":"Title","editor.view":"Display","editor.view_front":"Front panel","editor.view_list":"Port list","editor.view_both":"Front panel and list","editor.traffic_ports":"Traffic graph ports","editor.show_legend":"Show the legend","editor.compact":"Compact"},ee={"card.name":"Netgear JGS524PE","card.description":"Face avant, liste des ports et d\xE9bits d'un switch Netgear JGS524PE.","error.no_entry":"Aucun switch Netgear JGS524PE trouv\xE9. Ajoutez d'abord l'int\xE9gration.","error.not_loaded":"Le switch n'est pas charg\xE9. V\xE9rifiez l'int\xE9gration.","error.not_found":"Switch inconnu. Choisissez-le \xE0 nouveau dans les options de la carte.","error.generic":"Erreur : {error}","status.offline":"Switch injoignable, derni\xE8res donn\xE9es affich\xE9es","state.ok":"Normal","state.slow":"Plus lent que pr\xE9vu","state.missing":"Appareil attendu sans lien","state.empty":"Rien de branch\xE9","state.disabled":"Port d\xE9sactiv\xE9","state.unknown":"Inconnu","port.port":"Port","port.name":"Appareil","port.link":"Lien","port.speed":"Vitesse","port.expected":"Attendue","port.setting":"R\xE9glage","port.crc":"Erreurs CRC","port.rx":"Re\xE7u","port.tx":"Envoy\xE9","port.poe":"PoE","port.protected":"Port prot\xE9g\xE9 : il ne peut pas \xEAtre coup\xE9 depuis Home Assistant.","port.no_link":"Pas de lien","action.disable":"Couper","action.enable":"Activer","action.confirm_disable":"Couper le port {port} ?","action.confirm_enable":"Activer le port {port} ?","action.cancel":"Annuler","action.close":"Fermer","action.details":"D\xE9tails","traffic.title":"D\xE9bits (24 h)","traffic.missing":"Activez le capteur \xAB D\xE9bit total \xBB du port {port} pour voir ses d\xE9bits.","traffic.empty":"Pas encore de donn\xE9es de d\xE9bit.","editor.entry":"Switch","editor.title":"Titre","editor.view":"Affichage","editor.view_front":"Face avant","editor.view_list":"Liste des ports","editor.view_both":"Face avant et liste","editor.traffic_ports":"Ports du graphique des d\xE9bits","editor.show_legend":"Afficher la l\xE9gende","editor.compact":"Compact"},Ut={en:Ot,fr:ee};function se(r){let t=(r?.locale?.language??r?.language??navigator.language??"en").split("-")[0].toLowerCase();return t in Ut?t:"en"}function _(r,t,e={}){return(Ut[se(r)][t]??Ot[t]).replace(/\{(\w+)\}/g,(i,o)=>String(e[o]??""))}var Lt=["ok","slow","missing","empty","disabled"];function Y(r){if(r.enabled===!1)return"disabled";if(r.link===null)return"unknown";let t=r.expected_speed??0;return r.link?t>0&&(r.speed??0)<t?"slow":"ok":t>0?"missing":"empty"}function Z(r){return r?r>=1e3?`${r/1e3} Gbit/s`:`${r} Mbit/s`:"-"}function V(r,t){if(r==null)return"-";let e=r>=100?0:r>=10?1:2;return`${r.toLocaleString(t,{maximumFractionDigits:e})} Mbit/s`}function zt(r){let t=[],e=[];for(let s=1;s<=r;s++)(s%2?t:e).push(s);return[t,e]}var ie=["#257de0","#f47230","#00b894","#f2a600","#ee7fac","#008a17","#6a4ce2","#ec4647"],re=["#338ced","#e76624","#00a888","#d28e05","#e24d8b","#0aac23","#9887ef","#eb6263"],B=24*3600*1e3,oe=300*1e3,P=600,ht=170,b={left:44,right:8,top:8,bottom:20};function ne(r){let t=[];for(let e of r??[]){let s=Number.parseFloat(e.s);Number.isFinite(s)&&t.push({t:e.lu*1e3,v:s})}return t}function ae(r){if(!(r>0))return 1;let t=10**Math.floor(Math.log10(r));for(let e of[1,2,2.5,5,10])if(r<=e*t)return e*t;return 10*t}function ce(r,t){let e=null;for(let s of r){if(s.t>t)break;e=s.v}return e}var ut=class extends v{constructor(){super(...arguments);this.ports=[];this._series={};this._hover=null;this._fetchedKey="";this._fetchedAt=0;this._end=Date.now()}static{this.properties={hass:{attribute:!1},ports:{attribute:!1},_series:{state:!0},_hover:{state:!0}}}updated(){let e=this._entityIds(),s=e.join(",");!this.hass||!e.length||(s!==this._fetchedKey||Date.now()-this._fetchedAt>oe)&&(this._fetchedKey=s,this._fetchedAt=Date.now(),this._fetch(e))}_entityIds(){return this.ports.map(e=>e.total_entity).filter(e=>!!e)}async _fetch(e){if(!this.hass)return;let s=new Date,i=new Date(s.getTime()-B);try{let o=await this.hass.callWS({type:"history/history_during_period",start_time:i.toISOString(),end_time:s.toISOString(),entity_ids:e,minimal_response:!0,no_attributes:!0,significant_changes_only:!1}),n={};for(let p of e)n[p]=ne(o[p]);this._end=s.getTime(),this._series=n}catch{this._series={}}}render(){let s=!!this.hass?.themes?.darkMode?re:ie,i=this.ports.slice(0,s.length),o=i.filter(l=>!l.total_entity),n=i.map((l,$)=>({port:l,color:s[$],points:this._series[l.total_entity??""]??[]})).filter(l=>l.port.total_entity),p=this._end,a=p-B,u=ae(Math.max(0,...n.flatMap(l=>l.points.map($=>$.v)))),f=P-b.left-b.right,h=ht-b.top-b.bottom,g=l=>b.left+(Math.max(l,a)-a)/B*f,m=l=>b.top+h-l/u*h,R=l=>{if(!l.length)return"";let $="",x=null;for(let A of l){if(A.t<a){x=A;continue}$||($=`M${g(x?a:A.t)},${m(x?x.v:A.v)}`),$+=` H${g(A.t)} V${m(A.v)}`,x=A}return!$&&x&&($=`M${g(a)},${m(x.v)}`),x&&($+=` H${g(p)}`),$},_t=n.some(l=>l.points.length),$t=l=>new Date(l).toLocaleTimeString(this.hass?.locale?.language,{hour:"2-digit",minute:"2-digit"}),T=this._hover,G=T===null?null:a+(T-b.left)/f*B;return d`
      <div class="title">${_(this.hass,"traffic.title")}</div>
      ${n.length?d`<div class="chart">
            <svg
              viewBox="0 0 ${P} ${ht}"
              role="img"
              aria-label=${_(this.hass,"traffic.title")}
              @pointermove=${this._onMove}
              @pointerleave=${()=>this._hover=null}
            >
              ${[0,.5,1].map(l=>K`<line class="grid" x1=${b.left} x2=${P-b.right} y1=${m(u*l)} y2=${m(u*l)}></line>
                  <text class="axis" x=${b.left-4} y=${m(u*l)+3} text-anchor="end">${u*l}</text>`)}
              ${[a,a+B/2,p].map((l,$)=>K`<text class="axis" x=${g(l)} y=${ht-4}
                  text-anchor=${$===0?"start":$===2?"end":"middle"}>${$t(l)}</text>`)}
              ${n.map(l=>K`<path class="line" d=${R(l.points)} stroke=${l.color}></path>`)}
              ${T!==null&&G!==null?K`<line class="cross" x1=${T} x2=${T} y1=${b.top} y2=${b.top+h}></line>`:c}
            </svg>
            ${G!==null&&_t?d`<div class="tooltip" style="left:${Math.min(T,P-150)/P*100}%">
                  <div class="time">${$t(G)}</div>
                  ${n.map(l=>d`<div class="row">
                      <span class="swatch" style="background:${l.color}"></span>
                      <span class="name">${l.port.port} · ${l.port.name}</span>
                      <span class="value">${V(ce(l.points,G),this.hass?.locale?.language)}</span>
                    </div>`)}
                </div>`:c}
          </div>`:c}
      ${n.length&&!_t?d`<div class="note">${_(this.hass,"traffic.empty")}</div>`:c}
      ${n.length>1?d`<div class="legend">
            ${n.map(l=>d`<span class="item"><span class="swatch" style="background:${l.color}"></span>${l.port.port} · ${l.port.name}</span>`)}
          </div>`:c}
      ${o.map(l=>d`<div class="note">${_(this.hass,"traffic.missing",{port:l.port})}</div>`)}
    `}_onMove(e){let i=e.currentTarget.getBoundingClientRect();if(!i.width)return;let o=(e.clientX-i.left)/i.width*P;this._hover=Math.min(Math.max(o,b.left),P-b.right)}static{this.styles=N`
    :host {
      display: block;
    }
    .title {
      font-weight: 500;
      margin: 8px 0 4px;
      color: var(--primary-text-color);
    }
    .chart {
      position: relative;
    }
    svg {
      width: 100%;
      height: auto;
      display: block;
      touch-action: pan-y;
    }
    .grid {
      stroke: var(--divider-color, rgba(127, 127, 127, 0.25));
      stroke-width: 1;
    }
    .axis {
      fill: var(--secondary-text-color);
      font-size: 10px;
    }
    .line {
      fill: none;
      stroke-width: 2;
      stroke-linejoin: round;
    }
    .cross {
      stroke: var(--secondary-text-color);
      stroke-width: 1;
      stroke-dasharray: 3 3;
    }
    .tooltip {
      position: absolute;
      top: 0;
      pointer-events: none;
      background: var(--card-background-color, #fff);
      color: var(--primary-text-color);
      border: 1px solid var(--divider-color);
      border-radius: 6px;
      padding: 4px 8px;
      font-size: 12px;
      box-shadow: 0 2px 6px rgba(0, 0, 0, 0.2);
      max-width: 60%;
    }
    .tooltip .time {
      color: var(--secondary-text-color);
    }
    .row,
    .item {
      display: flex;
      align-items: center;
      gap: 6px;
    }
    .row .value {
      margin-left: auto;
      padding-left: 8px;
      font-variant-numeric: tabular-nums;
    }
    .swatch {
      width: 10px;
      height: 10px;
      border-radius: 2px;
      flex: none;
    }
    .legend {
      display: flex;
      flex-wrap: wrap;
      gap: 4px 12px;
      font-size: 12px;
      color: var(--secondary-text-color);
      margin-top: 4px;
    }
    .note {
      font-size: 12px;
      color: var(--secondary-text-color);
      margin-top: 4px;
    }
  `}};customElements.get("jgs524pe-traffic")||customElements.define("jgs524pe-traffic",ut);var le=Array.from({length:24},(r,t)=>String(t+1)),ft=class extends v{static{this.properties={hass:{attribute:!1},_config:{state:!0}}}setConfig(t){this._config=t}_schema(){let t=e=>_(this.hass,e);return[{name:"entry",selector:{config_entry:{integration:"jgs524pe"}}},{name:"title",selector:{text:{}}},{name:"view",selector:{select:{mode:"dropdown",options:[{value:"both",label:t("editor.view_both")},{value:"front",label:t("editor.view_front")},{value:"list",label:t("editor.view_list")}]}}},{name:"traffic_ports",selector:{select:{multiple:!0,mode:"dropdown",options:le}}},{name:"show_legend",selector:{boolean:{}}},{name:"compact",selector:{boolean:{}}}]}render(){if(!this._config)return c;let t={view:"both",show_legend:!0,compact:!1,...this._config,traffic_ports:(this._config.traffic_ports??[]).map(String)};return d`<ha-form
      .hass=${this.hass}
      .data=${t}
      .schema=${this._schema()}
      .computeLabel=${e=>_(this.hass,`editor.${e.name}`)}
      @value-changed=${this._changed}
    ></ha-form>`}_changed(t){t.stopPropagation();let e={...t.detail.value},s={type:this._config?.type??"custom:jgs524pe-card"};for(let[i,o]of Object.entries(e))if(i!=="type"&&!(o===""||o===void 0||o===null)){if(i==="traffic_ports"){let n=o.map(Number).sort((p,a)=>p-a);n.length&&(s[i]=n);continue}s[i]=o}this._config=s,this.dispatchEvent(new CustomEvent("config-changed",{detail:{config:s},bubbles:!0,composed:!0}))}};customElements.get("jgs524pe-card-editor")||customElements.define("jgs524pe-card-editor",ft);var F="jgs524pe-card",gt="jgs524pe",It=["front","list","both"],de={slow:"mdi:speedometer-slow",missing:"mdi:alert-circle-outline",disabled:"mdi:cancel"};function pe(r){return!r.link||!r.speed?"":r.speed>=1e3?`${r.speed/1e3}G`:`${r.speed}M`}var mt=class extends v{constructor(){super(...arguments);this._selected=null;this._confirm=!1;this._busy=!1;this._resolving=!1}static{this.properties={hass:{attribute:!1},_config:{state:!0},_data:{state:!0},_error:{state:!0},_selected:{state:!0},_confirm:{state:!0},_busy:{state:!0},_actionError:{state:!0}}}static getConfigElement(){return document.createElement("jgs524pe-card-editor")}static getStubConfig(){return{type:`custom:${F}`}}setConfig(e){if(!e)throw new Error("Invalid configuration");if(e.view&&!It.includes(e.view))throw new Error(`view must be one of ${It.join(", ")}`);if(e.traffic_ports&&!Array.isArray(e.traffic_ports))throw new Error("traffic_ports must be a list of port numbers");this._config?.entry!==e.entry&&this._unsubscribeAll(),this._config=e}getCardSize(){let e=this._config?.view??"both";return(e==="list"?0:3)+(e==="front"?0:6)+(this._config?.traffic_ports?.length?4:0)}getGridOptions(){return{columns:12,min_columns:6}}connectedCallback(){super.connectedCallback(),this._subscribe()}disconnectedCallback(){super.disconnectedCallback(),this._unsubscribeAll()}updated(){this._subscribe()}_unsubscribeAll(){let e=this._unsubscribe;this._unsubscribe=void 0,e?.then(s=>s()).catch(()=>{})}async _subscribe(){if(!this.hass||!this._config||!this.isConnected||this._unsubscribe||this._resolving)return;let e=this._config.entry;if(!e){this._resolving=!0;try{let s=await this.hass.callWS({type:"config_entries/get",domain:gt});e=(s.find(i=>i.state==="loaded")??s[0])?.entry_id}catch{e=void 0}finally{this._resolving=!1}if(!e){this._error=_(this.hass,"error.no_entry");return}if(this._unsubscribe||!this.isConnected)return}this._error=void 0,this._unsubscribe=this.hass.connection.subscribeMessage(s=>{this._data=s,this._error=void 0},{type:`${gt}/subscribe_ports`,entry_id:e}),this._unsubscribe.catch(s=>{this._unsubscribe=void 0;let i=`error.${s?.code}`;this._error=["not_loaded","not_found"].includes(s?.code??"")?_(this.hass,i):_(this.hass,"error.generic",{error:s?.message??String(s)})})}_t(e,s){return _(this.hass,e,s)}render(){if(!this._config)return c;let e=this._config,s=this._data,i=e.title??s?.title??"",o=e.view??"both",n=s?.ports.find(p=>p.port===this._selected);return d`
      <ha-card class=${e.compact?"compact":""}>
        ${i?d`<h1 class="card-header">${i}</h1>`:c}
        <div class="content">
          ${this._error?d`<div class="error">${this._error}</div>`:c}
          ${s&&!s.connected?d`<div class="warning">${this._t("status.offline")}</div>`:c}
          ${s&&o!=="list"?this._renderFront(s):c}
          ${n?this._renderDetails(n):c}
          ${s&&o!=="front"?this._renderList(s):c}
          ${s&&e.show_legend!==!1?this._renderLegend(s):c}
          ${s&&e.traffic_ports?.length?d`<jgs524pe-traffic
                .hass=${this.hass}
                .ports=${e.traffic_ports.map(p=>s.ports.find(a=>a.port===Number(p))).filter(p=>!!p)}
              ></jgs524pe-traffic>`:c}
        </div>
      </ha-card>
    `}_renderFront(e){let s=new Map(e.ports.map(n=>[n.port,n])),i=zt(e.port_count),o=Math.ceil(i[0].length/2);return d`
      <div class="panel" role="group" aria-label=${e.model??"JGS524PE"}>
        ${i.map((n,p)=>d`<div class="row ${p?"bottom":"top"}">
            ${n.map((a,u)=>{let f=s.get(a);return d`${u===o?d`<span class="gap"></span>`:c}${f?this._renderPort(f):d`<span class="port unknown"></span>`}`})}
          </div>`)}
      </div>
    `}_renderPort(e){let s=Y(e),i=de[s],o=`${this._t("port.port")} ${e.port} \xB7 ${e.name} \xB7 ${this._t(`state.${s}`)}`;return d`<button
      class="port ${s} ${this._selected===e.port?"selected":""}"
      title=${o}
      aria-label=${o}
      aria-pressed=${this._selected===e.port}
      @click=${()=>this._select(e.port)}
    >
      <span class="number">${e.port}</span>
      ${i?d`<ha-icon class="state-icon" .icon=${i}></ha-icon>`:d`<span class="speed">${pe(e)}</span>`}
      ${e.poe?d`<span class="poe" aria-hidden="true"></span>`:c}
      ${e.crc?d`<span class="crc" title="${this._t("port.crc")}: ${e.crc}"></span>`:c}
    </button>`}_select(e){this._selected=this._selected===e?null:e,this._confirm=!1,this._actionError=void 0}_renderDetails(e){let s=Y(e),i=this.hass?.locale?.language,o=e.enabled!==null&&!(e.enabled&&e.protected)&&!!this._data?.device_id,n=e.enabled?"disable":"enable";return d`
      <div class="details ${s}">
        <div class="details-header">
          <span class="dot ${s}"></span>
          <button class="link name" @click=${()=>this._moreInfo(e.link_entity)}>
            ${this._t("port.port")} ${e.port} · ${e.name}
          </button>
          <button class="icon-button" aria-label=${this._t("action.close")} @click=${()=>this._select(e.port)}>×</button>
        </div>
        <dl>
          <dt>${this._t("port.link")}</dt>
          <dd>${this._t(`state.${s}`)}${e.poe?d` · ${this._t("port.poe")}`:c}</dd>
          <dt>${this._t("port.speed")}</dt>
          <dd>${e.link?Z(e.speed):this._t("port.no_link")}</dd>
          ${e.expected_speed?d`<dt>${this._t("port.expected")}</dt>
                <dd>${Z(e.expected_speed)}</dd>`:c}
          <dt>${this._t("port.setting")}</dt>
          <dd>${e.setting??"-"}</dd>
          <dt>${this._t("port.crc")}</dt>
          <dd>${e.crc??"-"}</dd>
          <dt>${this._t("port.rx")}</dt>
          <dd>${V(e.rx_mbps,i)}</dd>
          <dt>${this._t("port.tx")}</dt>
          <dd>${V(e.tx_mbps,i)}</dd>
        </dl>
        ${e.enabled&&e.protected?d`<div class="note">${this._t("port.protected")}</div>`:c}
        ${o?d`<div class="actions">
              ${this._confirm?d`<span class="confirm">${this._t(`action.confirm_${n}`,{port:e.port})}</span>
                    <button class="button" @click=${()=>this._confirm=!1} ?disabled=${this._busy}>
                      ${this._t("action.cancel")}
                    </button>
                    <button class="button primary ${n}" @click=${()=>this._toggle(e)} ?disabled=${this._busy}>
                      ${this._t(`action.${n}`)}
                    </button>`:d`<button class="button ${n}" @click=${()=>this._confirm=!0}>${this._t(`action.${n}`)}</button>`}
            </div>`:c}
        ${this._actionError?d`<div class="error">${this._actionError}</div>`:c}
      </div>
    `}async _toggle(e){if(!(!this.hass||!this._data?.device_id)){this._busy=!0,this._actionError=void 0;try{await this.hass.callService(gt,"set_port_state",{device_id:this._data.device_id,ports:[e.port],enabled:!e.enabled}),this._confirm=!1}catch(s){this._actionError=s?.message??String(s)}finally{this._busy=!1}}}_moreInfo(e){e&&this.dispatchEvent(new CustomEvent("hass-more-info",{detail:{entityId:e},bubbles:!0,composed:!0}))}_renderList(e){return d`
      <table class="list">
        <thead>
          <tr>
            <th class="num">${this._t("port.port")}</th>
            <th>${this._t("port.name")}</th>
            <th>${this._t("port.link")}</th>
            <th class="num">${this._t("port.crc")}</th>
          </tr>
        </thead>
        <tbody>
          ${e.ports.map(s=>{let i=Y(s);return d`<tr
              class=${this._selected===s.port?"selected":""}
              @click=${()=>this._select(s.port)}
            >
              <td class="num">${s.port}</td>
              <td class="name">${s.name}</td>
              <td>
                <span class="dot ${i}"></span>
                ${i==="disabled"?this._t("state.disabled"):s.link?Z(s.speed):this._t(i==="missing"?"state.missing":"port.no_link")}
              </td>
              <td class="num ${s.crc?"has-crc":""}">${s.crc??"-"}</td>
            </tr>`})}
        </tbody>
      </table>
    `}_renderLegend(e){let s=e.ports.some(o=>o.expected_speed),i=Lt.filter(o=>s||o!=="slow"&&o!=="missing");return d`<div class="legend">
      ${i.map(o=>d`<span class="item"><span class="dot ${o}"></span>${this._t(`state.${o}`)}</span>`)}
      <span class="item"><span class="crc-dot"></span>${this._t("port.crc")}</span>
      <span class="item"><span class="poe-mark"></span>${this._t("port.poe")}</span>
    </div>`}static{this.styles=N`
    :host {
      --jgs-ok: var(--success-color, #43a047);
      --jgs-slow: var(--warning-color, #ffa600);
      --jgs-missing: var(--error-color, #db4437);
      --jgs-empty: color-mix(in srgb, var(--primary-text-color, #212121) 14%, transparent);
      --jgs-disabled: #3c3c3c;
      --jgs-panel: color-mix(in srgb, var(--primary-text-color, #212121) 6%, var(--card-background-color, #fff));
      display: block;
    }
    .content {
      padding: 0 16px 16px;
    }
    ha-card:not(:has(.card-header)) .content {
      padding-top: 16px;
    }
    .compact .content {
      padding: 0 8px 8px;
    }
    .error,
    .warning {
      padding: 8px;
      border-radius: 6px;
      margin-bottom: 8px;
      color: var(--primary-text-color);
    }
    .error {
      background: color-mix(in srgb, var(--jgs-missing) 18%, transparent);
    }
    .warning {
      background: color-mix(in srgb, var(--jgs-slow) 20%, transparent);
    }
    .panel {
      background: var(--jgs-panel);
      border-radius: 8px;
      padding: 8px;
      display: grid;
      gap: 6px;
      overflow-x: auto;
    }
    .row {
      display: grid;
      grid-template-columns: repeat(6, minmax(24px, 1fr)) 10px repeat(6, minmax(24px, 1fr));
      gap: 4px;
    }
    .port {
      position: relative;
      aspect-ratio: 1 / 0.9;
      border: none;
      border-radius: 4px;
      padding: 0;
      cursor: pointer;
      font: inherit;
      font-size: 11px;
      line-height: 1.1;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      color: #fff;
      background: var(--jgs-empty);
      outline-offset: 2px;
      clip-path: polygon(0 0, 100% 0, 100% 78%, 72% 78%, 72% 100%, 28% 100%, 28% 78%, 0 78%);
    }
    .row.bottom .port {
      clip-path: polygon(0 22%, 28% 22%, 28% 0, 72% 0, 72% 22%, 100% 22%, 100% 100%, 0 100%);
    }
    .compact .port {
      font-size: 10px;
    }
    .port.ok {
      background: var(--jgs-ok);
    }
    .port.slow {
      background: var(--jgs-slow);
    }
    .port.missing {
      background: var(--jgs-missing);
    }
    .port.empty,
    .port.unknown {
      color: var(--primary-text-color);
    }
    .port.disabled {
      background: repeating-linear-gradient(135deg, var(--jgs-disabled) 0 4px, #555 4px 8px);
    }
    .port.selected {
      outline: 2px solid var(--primary-color);
    }
    .port:focus-visible {
      outline: 2px solid var(--primary-color);
    }
    .port .number {
      font-weight: 600;
    }
    .row.bottom .port .number {
      margin-top: 18%;
    }
    .row.top .port .number {
      margin-top: -18%;
    }
    .port .speed {
      font-size: 9px;
      opacity: 0.9;
    }
    .state-icon {
      --mdc-icon-size: 14px;
    }
    .port .poe {
      position: absolute;
      left: 3px;
      width: 5px;
      height: 5px;
      border-radius: 1px;
      background: #ffd54f;
      box-shadow: 0 0 0 1px rgba(0, 0, 0, 0.35);
    }
    .row.top .port .poe {
      top: 3px;
    }
    .row.bottom .port .poe {
      bottom: 3px;
    }
    .port .crc,
    .crc-dot {
      width: 7px;
      height: 7px;
      border-radius: 50%;
      background: var(--jgs-missing);
      box-shadow: 0 0 0 1.5px #fff;
    }
    .port .crc {
      position: absolute;
      right: 3px;
    }
    .row.top .port .crc {
      top: 3px;
    }
    .row.bottom .port .crc {
      bottom: 3px;
    }
    .gap {
      display: block;
    }
    .details {
      margin-top: 8px;
      border: 1px solid var(--divider-color);
      border-radius: 8px;
      padding: 8px 12px;
    }
    .details-header {
      display: flex;
      align-items: center;
      gap: 8px;
      font-weight: 500;
    }
    .details dl {
      display: grid;
      grid-template-columns: max-content 1fr;
      gap: 2px 12px;
      margin: 8px 0;
      font-size: 14px;
    }
    .details dt {
      color: var(--secondary-text-color);
    }
    .details dd {
      margin: 0;
    }
    .link,
    .icon-button {
      background: none;
      border: none;
      color: inherit;
      font: inherit;
      cursor: pointer;
      padding: 0;
      text-align: left;
    }
    .icon-button {
      margin-left: auto;
      font-size: 20px;
      line-height: 1;
      color: var(--secondary-text-color);
    }
    .actions {
      display: flex;
      align-items: center;
      gap: 8px;
      flex-wrap: wrap;
    }
    .confirm {
      flex: 1 1 auto;
    }
    .button {
      border: 1px solid var(--divider-color);
      border-radius: 18px;
      padding: 6px 14px;
      background: none;
      color: var(--primary-text-color);
      font: inherit;
      cursor: pointer;
    }
    .button.primary.disable {
      background: var(--jgs-missing);
      border-color: var(--jgs-missing);
      color: #fff;
    }
    .button.primary.enable {
      background: var(--primary-color);
      border-color: var(--primary-color);
      color: var(--text-primary-color, #fff);
    }
    .button[disabled] {
      opacity: 0.5;
      cursor: default;
    }
    .note {
      font-size: 12px;
      color: var(--secondary-text-color);
    }
    .list {
      width: 100%;
      border-collapse: collapse;
      margin-top: 8px;
      font-size: 14px;
    }
    .compact .list {
      font-size: 12px;
    }
    .list th {
      text-align: left;
      font-weight: 500;
      color: var(--secondary-text-color);
      border-bottom: 1px solid var(--divider-color);
      padding: 4px;
    }
    .list td {
      padding: 3px 4px;
      border-bottom: 1px solid color-mix(in srgb, var(--divider-color) 50%, transparent);
    }
    .list tr {
      cursor: pointer;
    }
    .list tr.selected td {
      background: color-mix(in srgb, var(--primary-color) 12%, transparent);
    }
    .list .num {
      text-align: right;
      font-variant-numeric: tabular-nums;
      width: 1%;
      white-space: nowrap;
    }
    .list .name {
      overflow-wrap: anywhere;
    }
    .list .has-crc {
      color: var(--jgs-missing);
      font-weight: 600;
    }
    .dot {
      display: inline-block;
      width: 10px;
      height: 10px;
      border-radius: 50%;
      background: var(--jgs-empty);
      vertical-align: baseline;
      margin-right: 4px;
      flex: none;
    }
    .dot.ok {
      background: var(--jgs-ok);
    }
    .dot.slow {
      background: var(--jgs-slow);
    }
    .dot.missing {
      background: var(--jgs-missing);
    }
    .dot.disabled {
      background: repeating-linear-gradient(135deg, var(--jgs-disabled) 0 2px, #777 2px 4px);
    }
    .legend {
      display: flex;
      flex-wrap: wrap;
      gap: 4px 12px;
      margin-top: 8px;
      font-size: 12px;
      color: var(--secondary-text-color);
    }
    .legend .item {
      display: inline-flex;
      align-items: center;
      gap: 4px;
    }
    .legend .dot {
      margin-right: 0;
    }
    .poe-mark {
      width: 6px;
      height: 6px;
      border-radius: 1px;
      background: #ffd54f;
      box-shadow: 0 0 0 1px rgba(0, 0, 0, 0.35);
    }
  `}};customElements.get(F)||customElements.define(F,mt);window.customCards=window.customCards??[];window.customCards.some(r=>r.type===F)||window.customCards.push({type:F,name:_(void 0,"card.name"),description:_(void 0,"card.description"),preview:!0});export{F as CARD_TYPE,mt as Jgs524peCard};
