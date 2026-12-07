import json, sys

def main():
    print(json.dumps({"notes": sys.argv[1:]}))

if __name__ == "__main__":
    main()
