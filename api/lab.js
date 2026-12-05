const {randomUUID} = require('node:crypto');
module.exports = (req,res) => {
  const mode = req.query.mode || 'health';
  const id = randomUUID();
  let status = 200, outcome = 'Connectivity confirmed';
  if(req.method !== 'GET'){status=405;outcome='Method not allowed';}
  else if(mode === 'challenge'){status=req.headers['x-lab-test']==='NVME-TRAINING'?200:403;outcome=status===200?'Training marker verified':'Training marker rejected';}
  else if(mode !== 'health'){status=404;outcome='Unknown training endpoint';}
  const event={id,time:new Date().toISOString(),status,outcome};
  console.log(JSON.stringify(event));
  res.setHeader('Cache-Control','no-store');
  res.setHeader('X-Content-Type-Options','nosniff');
  res.status(status).json(event);
};
