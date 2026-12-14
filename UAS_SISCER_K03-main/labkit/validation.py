
# ==========================================
# VALIDASI INPUT SISTEM LAB-KIT
# ==========================================

def validate_input(data):
    """
    Memeriksa kelengkapan dan kebenaran
    input kondisi laboratorium.
    """

    # Lima atribut wajib
    required_fields = [
        "authorized",
        "primary_display_ok",
        "backup_display_ok",
        "network_ok",
        "kit_available"
    ]

    # Memeriksa apakah data berupa dictionary
    if not isinstance(data, dict):
        return False, "Input harus berupa dictionary."

    errors = []

    # Memeriksa kelengkapan dan nilai None
    for field in required_fields:

        if field not in data:
            errors.append(
                f"Data {field} belum tersedia."
            )

        elif data[field] is None:
            errors.append(
                f"Data {field} bernilai None."
            )

    # Memeriksa nilai harus integer 0 atau 1
    for field in required_fields:

        if field in data and data[field] is not None:

            if type(data[field]) is not int:
                errors.append(
                    f"Nilai {field} harus berupa integer."
                )

            elif data[field] not in (0, 1):
                errors.append(
                    f"Nilai {field} harus 0 atau 1."
                )

    # Jika ditemukan kesalahan
    if errors:
        return False, "\n".join(errors)

    # Jika seluruh input benar
    return True, "Input valid."
