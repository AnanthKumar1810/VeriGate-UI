let input='';
process.stdin.setEncoding('utf8');
process.stdin.on('data',chunk=>input+=chunk);
process.stdin.on('end',async()=>{
  try {
    const {model,payload}=JSON.parse(input);
    if(!/^[a-zA-Z0-9.-]+$/.test(model)) throw new Error('Invalid model');
    const response=await fetch(`https://generativelanguage.googleapis.com/v1beta/models/${model}:generateContent`,{
      method:'POST',signal:AbortSignal.timeout(45000),
      headers:{'x-goog-api-key':process.env.GEMINI_API_KEY,'Content-Type':'application/json'},body:JSON.stringify(payload)});
    console.log(JSON.stringify({status:response.status,body:await response.json()}));
  } catch(error) { console.log(JSON.stringify({status:0,error:error.name,code:error.cause?.code||error.name})); }
});
