import json, os, sys, time
from eth_account import Account
from genlayer_py import create_client, studionet, studio_devnet

CHAINS = {"studionet": studionet, "next": studio_devnet}
WALLETS = {
    "agent": ("~/.local/share/genlayer/agent-wallet.key",
              "0x15232bd39dAf3aDeD2372CBc9ad9019E21A70725"),
    "testnet": ("~/.local/share/wallet-testnet/wallet-testnet.key",
                "0xaC6A6f1a639EF3f741e9a3FC93c6dca6704336Af"),
}

def setup(chain_name, wallet_name):
    path, addr = WALLETS[wallet_name]
    key = open(os.path.expanduser(path)).read().strip()
    acct = Account.from_key(key)
    assert acct.address.lower() == addr.lower(), acct.address
    return create_client(chain=CHAINS[chain_name], account=acct), acct

def hx(tx):
    h = tx.hex() if isinstance(tx, (bytes, bytearray)) else str(tx)
    return h if h.startswith("0x") else "0x" + h

def wait(client, h, label):
    for i in range(60):
        try:
            r = client.wait_for_transaction_receipt(
                transaction_hash=h, wait_until="decided", interval=5000, retries=1)
            print(label, "receipt", json.dumps(r, default=str)[:1200], flush=True)
            return r
        except Exception as e:
            print(label, "waiting", i, str(e)[:160], flush=True)
            time.sleep(10)
    raise RuntimeError(f"{label} timeout")

def fees_for(client, acct, contract, method, args, value):
    est = client.estimate_transaction_fees_for_write(
        address=contract, function_name=method, account=acct, args=args, value=value)
    return {"distribution": est["distribution"], "feeValue": est["feeValue"]}

if __name__ == "__main__":
    chain_name, wallet_name, cmd = sys.argv[1], sys.argv[2], sys.argv[3]
    client, acct = setup(chain_name, wallet_name)
    if cmd == "balance":
        print(client.get_balance(acct.address))
    elif cmd == "deploy":
        code = open(os.path.expanduser(
            "~/workspace/genlayer/builder2/milestone_escrow.py")).read()
        try:
            est = client.estimate_transaction_fees()
            fees = {"distribution": est["distribution"], "feeValue": est["feeValue"]}
        except Exception as e:
            print("fee estimate failed:", str(e)[:200], flush=True); fees = None
        tx = client.deploy_contract(code=code, account=acct, fees=fees)
        h = hx(tx); print("DEPLOY_TX", h, flush=True)
        r = wait(client, h, "deploy")
        print("DEPLOY_RESULT", json.dumps(r, default=str)[:3000], flush=True)
    elif cmd == "write":
        contract, method = sys.argv[4], sys.argv[5]
        args = json.loads(sys.argv[6]) if len(sys.argv) > 6 else []
        value = int(sys.argv[7]) if len(sys.argv) > 7 else 0
        fees = fees_for(client, acct, contract, method, args, value)
        tx = client.write_contract(address=contract, function_name=method,
                                   account=acct, args=args, value=value, fees=fees)
        h = hx(tx); print("TX", method, h, flush=True)
        wait(client, h, method)
    elif cmd == "read":
        contract, method = sys.argv[4], sys.argv[5]
        args = json.loads(sys.argv[6]) if len(sys.argv) > 6 else []
        print(json.dumps(client.read_contract(
            address=contract, function_name=method, args=args), default=str))
    elif cmd == "tx":
        print(json.dumps(client.get_transaction(
            transaction_hash=sys.argv[4]), default=str)[:4000])
