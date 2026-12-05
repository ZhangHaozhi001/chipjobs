// Round-8 read-only verification: escrow getters + circuit 26.2.419 existence.
import { ethers } from 'ethers';

const RPCS = ['https://rpc.xlayer.tech', 'https://xlayerrpc.okx.com'];
const ESCROW = '0x1104969465cfEe9d874aCd997D4a4B3E78986dab';
const CPU419 = '0xf70d324da8c1c4cb0de3ff147e53e7e9db543c4e'; // Lingxi Circuits contract
const OWNER = '0x333333386231bad0d5c1819205adeaf3c62df7da';

const escrowAbi = [
  'function factory() view returns (address)',
  'function feeRecipient() view returns (address)',
  'function FEE_BPS() view returns (uint256)',
  'function bountyCount() view returns (uint256)',
];
const circuitsAbi = [
  'function ownerOf(uint256) view returns (address)',
  'function nextId() view returns (uint256)',
  'function transistors() view returns (address)',
  'function TAPEOUT_FEE() view returns (uint256)',
];

for (const rpc of RPCS) {
  const p = new ethers.JsonRpcProvider(rpc, 196);
  const esc = new ethers.Contract(ESCROW, escrowAbi, p);
  const cir = new ethers.Contract(CPU419, circuitsAbi, p);
  const out = { rpc };
  try {
    out.block = await p.getBlockNumber();
    out.factory = await esc.factory();
    out.feeRecipient = await esc.feeRecipient();
    out.FEE_BPS = (await esc.FEE_BPS()).toString();
    out.bountyCount = (await esc.bountyCount()).toString();
  } catch (e) { out.escrowErr = e.message.slice(0, 120); }
  try {
    out.circuit26Owner = await cir.ownerOf(26);
    out.nextId = (await cir.nextId()).toString();
    out.transistors = await cir.transistors();
    out.tapeoutFee = ethers.formatEther(await cir.TAPEOUT_FEE());
  } catch (e) { out.circuitsErr = e.message.slice(0, 160); }
  console.log(JSON.stringify(out, null, 1));
}
console.log('expected owner:', OWNER);
