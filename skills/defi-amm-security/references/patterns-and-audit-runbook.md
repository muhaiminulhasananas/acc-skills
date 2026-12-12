# Hardened patterns and audit runbook

For AMM/pool/LP-vault/swap code: `swap`/`deposit`/`withdraw`/`mint`/`burn`
holding balances, share math reading `token.balanceOf(address(this))`,
new admin surface (fee setters, pausers, oracle updates). Prefer hardened
libraries over hand-rolled equivalents. **Execution safety:** audit
commands only in trusted checkout/disposable sandbox; never splice
untrusted names/paths/RPC URLs/keys/flags into shell; ask before installs
or long fuzz/static jobs; no secrets in examples/logs/reports.

## Reentrancy (CEI + guard)
Transfer-before-decrement lets a token callback re-enter and withdraw
again. Hardened:
```solidity
import {ReentrancyGuard} from "@openzeppelin/contracts/utils/ReentrancyGuard.sol";
import {SafeERC20} from "@openzeppelin/contracts/token/ERC20/utils/SafeERC20.sol";
using SafeERC20 for IERC20;
function withdraw(uint256 amount) external nonReentrant {
    require(balances[msg.sender] >= amount, "Insufficient");
    balances[msg.sender] -= amount;          // effect
    token.safeTransfer(msg.sender, amount);  // interaction
}
```
Never write your own guard; guard all value-moving entrypoints
(cross-function reentry via stale sibling state is the usual bypass).

## Donation / inflation
`shares = assets*totalShares/balanceOf(this)` — denominator is
attacker-controllable (donate, inflate price, victim rounds to ~0). Track
internal `_totalAssets`, measure actual arrival (covers fee-on-transfer):
`received = balanceAfter - balanceBefore` around `safeTransferFrom`;
`shares = totalShares==0 ? received : received*totalShares/_totalAssets`;
then update both totals. Add min-liquidity burn/virtual offset; test
donate-then-victim profits zero.

## Oracle, slippage, math, admin
Spot is flash-loan movable; TWAP e.g. 30 min: `observe([1800,0])` on
`IUniswapV3Pool`, `twapTick = (cum[1]-cum[0])/(30 minutes)`,
`TickMath.getSqrtRatioAtTick(twapTick)`; window sized to value secured,
external feeds need staleness checks. Every swap enforces caller
`amountOutMin` + `deadline` before executing. Reserve products use
`FullMath.mulDiv(a,b,c)`, not naive `a*b/c`. Admin: `Ownable2Step`
explicit acceptance, `setFee`/`pause` gated `onlyOwner`, events/bounds,
pause exists and is tested without trapping withdrawals forever.

## Tools / checklist
```bash
pip install slither-analyzer && slither . --exclude-dependencies
echidna-test . --contract YourAMM --config echidna.yaml
forge test --fuzz-runs 10000
```
`nonReentrant`+CEI · share math independent of raw balance · `SafeERC20`,
actual-received deposits · TWAP oracle · min-out+deadline · `mulDiv`,
deliberate rounding · gated admin, tested pause · static+fuzz before
production, findings triaged in writing.
