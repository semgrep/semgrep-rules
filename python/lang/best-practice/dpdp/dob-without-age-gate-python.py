def register(request):
    # ruleid: dob-without-age-gate-python
    dob = request.data["dob"]
    # ruleid: dob-without-age-gate-python
    birth = request.POST.get("date_of_birth")
    return dob, birth


def register_gated(request):
    dob = request.data["dob"]
    age = years_since(dob)
    # ok: dob-without-age-gate-python
    if age < 18:
        return reject()
    return dob


def register_verified(request):
    # ok: dob-without-age-gate-python
    dob = request.form["birth_date"]
    verify_age(dob)
    return dob


def unrelated(request):
    # ok: dob-without-age-gate-python
    city = request.data["city"]
    return city
