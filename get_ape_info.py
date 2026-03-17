from web3 import Web3
from web3.providers.rpc import HTTPProvider
import requests
import json

bayc_address = "0xBC4CA0EdA7647A8aB7C2061c2E118A18a936f13D"
contract_address = Web3.to_checksum_address(bayc_address)

# Load ABI
with open('ape_abi.json', 'r') as f:
    abi = json.load(f)

############################
# Connect to an Ethereum node
api_url = "https://mainnet.infura.io/v3/d5fec1bb98da4a07a6495e2cb7d03b2d" 
provider = HTTPProvider(api_url)
web3 = Web3(provider)


def get_ape_info(ape_id):
    assert isinstance(ape_id, int), f"{ape_id} is not an int"
    assert 0 <= ape_id, f"{ape_id} must be at least 0"
    assert 9999 >= ape_id, f"{ape_id} must be less than 10,000"

    data = {'owner': "", 'image': "", 'eyes': ""}

    # connect to contract
    contract = web3.eth.contract(address=contract_address, abi=abi)

    # 1. Get owner
    owner = contract.functions.ownerOf(ape_id).call()

    # 2. Get tokenURI (metadata location)
    token_uri = contract.functions.tokenURI(ape_id).call()

    # 3. Convert IPFS URI → HTTP gateway
    if token_uri.startswith("ipfs://"):
        metadata_url = "https://ipfs.io/ipfs/" + token_uri[7:]
    else:
        metadata_url = token_uri

    # 4. Get metadata JSON
    response = requests.get(metadata_url, timeout=20)
    response.raise_for_status()
    metadata = response.json()

    # 5. Extract image
    image = metadata.get("image", "")

    # 6. Extract eyes trait
    eyes = ""
    for attr in metadata.get("attributes", []):
        if attr.get("trait_type") == "Eyes":
            eyes = attr.get("value")
            break

    # fill dictionary
    data['owner'] = owner
    data['image'] = image
    data['eyes'] = eyes

    assert isinstance(data, dict), f'get_ape_info{ape_id} should return a dict'
    assert all([a in data.keys() for a in
                ['owner', 'image', 'eyes']]), f"return value should include the keys 'owner','image' and 'eyes'"
    return data