// Read request JSON from stdin. Credentials remain in the environment.
let input='';
process.stdin.setEncoding('utf8');
process.stdin.on('data',chunk=>input+=chunk);
process.stdin.on('end',async()=>{
  try {
    const response=await fetch('https://api.openai.com/v1/responses',{
      method:'POST',signal:AbortSignal.timeout(45000),
      headers:{Authorization:'Bearer '+process.env.OPENAI_API_KEY,'Content-Type':'application/json'},body:input});
    const body=await response.json();
    // Never echo request headers or credentials into logs.
    console.log(JSON.stringify({status:response.status,body}));
  } catch(error) { console.log(JSON.stringify({status:0,error:error.name+': '+error.message})); }
});
