const words = JSON.parse(require('fs').readFileSync('C:\\Users\\dyate\\Pictures\\Open Code $$\\seed367.json', 'utf8'));

async function oracleVerify(wordTuples) {
    const payload = {
        jsonrpc: "2.0",
        id: 1,
        method: "tools/call",
        params: {
            name: "verify_mod7_codebook",
            arguments: { words: wordTuples }
        }
    };
    const resp = await fetch('https://stellarator.site/mcp/oracle', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'Accept': 'application/json, text/event-stream' },
        body: JSON.stringify(payload)
    });
    return await resp.json();
}

async function runTests() {
    const r1 = await oracleVerify([[0,0,0,0,0], [3,0,0,0,0]]);
    console.log("Test diff (3,0,0,0,0):", JSON.stringify(r1.result.content[0].text));

    const r2 = await oracleVerify([[0,0,0,0,0], [3,3,3,3,3]]);
    console.log("Test diff (3,3,3,3,3):", JSON.stringify(r2.result.content[0].text));

    const r3 = await oracleVerify([[0,0,0,0,0], [1,0,0,0,0]]);
    console.log("Test diff (1,0,0,0,0):", JSON.stringify(r3.result.content[0].text));

    const r4 = await oracleVerify([[0,0,0,0,0], [0,0,0,0,0]]);
    console.log("Test duplicado:", JSON.stringify(r4.result.content[0].text));
}

runTests().catch(console.error);