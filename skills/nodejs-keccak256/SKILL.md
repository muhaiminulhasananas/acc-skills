---
name: nodejs-keccak256
description: Avoid the Ethereum hashing trap in JavaScript/TypeScript — Node crypto sha3-256 is NIST SHA3, not Keccak-256, and silently corrupts function selectors, event topics, EIP-712 hashes, storage slots, and address derivation. Use when hashing anything for Ethereum in JS/TS or debugging a selector, signature, slot, or address that will not match.
---

# Keccak-256 is not SHA3-256 (and Node will not warn you)

Ethereum standardized on the original Keccak submission; NIST later changed
the padding when standardizing SHA3. Same family, different outputs for every
input. Node's `crypto.createHash('sha3-256')` implements the NIST version, so
using it for Ethereum data produces plausible-looking 32-byte hashes that are
simply wrong — no exception, no warning, just selectors that match no
function, signatures that never verify, and slots that read empty storage.

## The rule

Anything Ethereum-flavored — selectors, topics, EIP-712, Merkle leaves,
mapping slots, CREATE2 salt hashing, address derivation — uses a Keccak-aware
helper from the library already in the project (`ethers`, `viem`, `web3`),
never Node's `sha3-256`. If a codebase genuinely needs NIST SHA3 for a
non-Ethereum purpose, name the wrapper accordingly (`nistSha3`) so the next
reader does not "reuse" it for a selector.

## Correct patterns

ethers v6:

```ts
import { keccak256, toUtf8Bytes, id, solidityPackedKeccak256, AbiCoder } from 'ethers';

const topic = id('Transfer(address,address,uint256)');   // event topic
const selector = id('transfer(address,uint256)').slice(0, 10);
const typeHash = keccak256(toUtf8Bytes('Transfer(address from,address to,uint256 value)'));
const packed = solidityPackedKeccak256(['address', 'uint256'], [addr, 100n]);
```

viem:

```ts
import { keccak256, toBytes, encodePacked } from 'viem';
const hash = keccak256(toBytes('hello'));
```

Watch the input encoding as carefully as the algorithm: hashing the UTF-8 of
a hex *string* (`"0x1234…"`) is not hashing the bytes it represents. Libraries
distinguish these (`toUtf8Bytes` vs hex input) — pick deliberately, because
this bug produces the same silent-wrong-hash symptom.

## Two derivations that bite

Mapping storage slot — key and slot are ABI-encoded (padded), not packed:

```ts
const slot = keccak256(
  AbiCoder.defaultAbiCoder().encode(['address', 'uint256'], [key, mappingSlot]),
);
```

Address from an uncompressed public key — drop the `0x04` prefix byte, hash
the remaining 64 bytes, take the last 20:

```ts
const address = '0x' + keccak256(pubkeyBytes.slice(1)).slice(-40);
```

## Debugging a mismatch

1. Reproduce with a known vector. `keccak256` of empty bytes is
   `0xc5d2460186f7233c927e7db2dcc703c0e500b653ca82273b7bfad8045d85a470`;
   NIST sha3-256 of empty input starts `a7ffc6f8…`. One call tells you which
   algorithm a helper really is.
2. Check the input bytes next: string vs bytes, packed vs ABI-encoded,
   missing length prefixes in Merkle leaves.
3. Audit the repo for the trap:

```bash
grep -rn "createHash.*sha3" --include='*.ts' --include='*.js' . --exclude-dir=node_modules
```

Every hit in an Ethereum path is a bug until proven otherwise.

## Pitfalls

- Assuming "sha3" in a library name means Keccak (or vice versa) — check the
  empty-input vector.
- Hashing a checksummed address string instead of its 20 bytes.
- Using packed encoding where the contract uses `abi.encode`, or the reverse.
- Rolling your own Keccak from a snippet instead of the audited library
  already in the dependency tree.

## Verification gate

A hashing change is verified against at least one independent known vector
(empty input, a well-known selector like `transfer` → `0xa9059cbb`, or an
on-chain value read back), not merely by the code running without error.
