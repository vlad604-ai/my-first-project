const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage();
await p.goto('file:///home/user/my-first-project/projet_rdc/dossier/dossier_client.html',{waitUntil:'load'});
await p.pdf({path:'/home/user/my-first-project/projet_rdc/dossier/DOMOVA_dossier_client_RDC.pdf',width:'297mm',height:'210mm',printBackground:true});
await b.close();})();
