class SecurityLayer:
    def __init__(self):
        pass


    def request_confirmation(self, description: str) -> bool:
        print('\n[security] Action requires confirmation:')
        print(description)
        while True:
            ans = input('Confirm? (yes/no): ').strip().lower()
            if ans in ('y','yes'):
              return True
            if ans in ('n','no'):
               return False