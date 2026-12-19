"""Mock of IF-410 v2, the agent's access check (one object `access`, A-325), with the guard of the graph web part that asks it (protected, A-321). Complexity 1: two functions and the
guard's answers (the status and code of IF-104). Fidelity: no HTTP, no sessions; the guard is the consumer side of the contract."""


class AccessCheckMock:
    def __init__(self, accounts=("anna", "ben"), owners=("anna",)):
        self.accounts, self.owners = set(accounts), set(owners)

    def account_of(self, request):
        account = request.get("account")
        return account if account in self.accounts else None

    def is_owner(self, account):
        return account in self.owners


def guard(check, request, write):
    """what the graph web part answers for `request` ({"account": name or None}); `write` True for a change: (status, code) or (200, None)"""
    try:
        account = check.account_of(request)
        if account is None:
            return 401, "not_logged_in"
        if write and not check.is_owner(account):
            return 403, "not_owner"
    except Exception:
        return 500, "check_failed"
    return 200, None
