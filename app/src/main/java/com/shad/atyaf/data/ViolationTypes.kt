package com.shad.atyaf.data

data class ViolationNode(
    val id: String,
    val label: String,
    val telegramReason: String,
    val askReason: Boolean = true,
    val children: List<ViolationNode> = emptyList()
) {
    val isLeaf: Boolean get() = children.isEmpty()
}

val VIOLATION_TREE: List<ViolationNode> = listOf(
    ViolationNode(
        id = "dislike",
        label = "لم يعجبني",
        telegramReason = "other",
        askReason = false
    ),
    ViolationNode(
        id = "child_abuse",
        label = "إساءة للأطفال",
        telegramReason = "childabuse",
        children = listOf(
            ViolationNode("child_abuse_sexual", "إساءة جنسية لأطفال", "childabuse"),
            ViolationNode("child_abuse_assault", "اعتداء جنسي على الأطفال", "childabuse")
        )
    ),
    ViolationNode(
        id = "violence",
        label = "عنف",
        telegramReason = "violence",
        children = listOf(
            ViolationNode("violence_insults", "إهانات أو معلومات مضللة", "violence"),
            ViolationNode("violence_gore", "رسومات أو محتوى مشبوه", "violence"),
            ViolationNode("violence_severe", "عنف شديد، تشريح", "violence"),
            ViolationNode("violence_hate", "خطاب أو رموز كراهية", "violence"),
            ViolationNode("violence_call", "دعوة للعنف", "violence"),
            ViolationNode("violence_orgcrime", "جريمة منظمة", "violence"),
            ViolationNode("violence_terror", "إرهاب", "violence"),
            ViolationNode("violence_animal", "إساءة لحيوان", "violence")
        )
    ),
    ViolationNode(
        id = "illegal_goods",
        label = "سلع وخدمات غير قانونية",
        telegramReason = "illegaldrugs",
        children = listOf(
            ViolationNode("illegal_weapons", "أسلحة", "illegaldrugs"),
            ViolationNode("illegal_drugs", "مخدرات", "illegaldrugs"),
            ViolationNode("illegal_docs", "وثائق مزيفة", "illegaldrugs"),
            ViolationNode("illegal_money", "مال مزيف", "illegaldrugs"),
            ViolationNode("illegal_hacking", "أدوات وبرامج اختراق", "illegaldrugs"),
            ViolationNode("illegal_fake_goods", "بضائع مزيفة", "illegaldrugs"),
            ViolationNode("illegal_other", "سلع وخدمات أخرى", "illegaldrugs")
        )
    ),
    ViolationNode(
        id = "adult_illegal",
        label = "محتوى للكبار غير قانوني",
        telegramReason = "pornography",
        children = listOf(
            ViolationNode(
                id = "adult_child_abuse",
                label = "إساءة للأطفال",
                telegramReason = "childabuse",
                children = listOf(
                    ViolationNode("adult_child_abuse_sexual", "إساءة جنسية لأطفال", "childabuse"),
                    ViolationNode("adult_child_abuse_assault", "اعتداء جنسي على الأطفال", "childabuse")
                )
            ),
            ViolationNode("adult_services", "خدمات جنسية غير مصرّح بها", "pornography"),
            ViolationNode("adult_animal", "إساءة لحيوان", "pornography"),
            ViolationNode("adult_nonconsensual", "صور جنسية دون موافقة", "pornography"),
            ViolationNode("adult_pornography", "إباحية", "pornography"),
            ViolationNode("adult_other", "محتوى جنسي غير قانوني آخر", "pornography")
        )
    ),
    ViolationNode(
        id = "private_info",
        label = "معلومات خاصة",
        telegramReason = "personaldetails",
        children = listOf(
            ViolationNode("private_photos", "صور خاصة", "personaldetails"),
            ViolationNode("private_phone", "رقم الهاتف", "personaldetails"),
            ViolationNode("private_address", "العنوان", "personaldetails"),
            ViolationNode("private_docs", "وثائق أو بيانات مسروقة", "personaldetails"),
            ViolationNode("private_other", "معلومات شخصية أخرى", "personaldetails")
        )
    ),
    ViolationNode(
        id = "scam",
        label = "نصب أو احتيال",
        telegramReason = "fake",
        children = listOf(
            ViolationNode("scam_impersonation", "انتحال شخصية", "fake"),
            ViolationNode("scam_financial", "مطالبات مالية خادعة أو غير واقعية", "fake"),
            ViolationNode("scam_malware", "برامج ضارة أو تصيّد", "fake"),
            ViolationNode("scam_seller", "بائع أو منتج أو خدمة احتيالية", "fake")
        )
    ),
    ViolationNode(
        id = "copyright",
        label = "حقوق النشر",
        telegramReason = "copyright",
        askReason = true
    ),
    ViolationNode(
        id = "spam",
        label = "إزعاج",
        telegramReason = "spam",
        children = listOf(
            ViolationNode("spam_insults", "إهانات أو معلومات مضللة", "spam"),
            ViolationNode("spam_promo_illegal", "ترويج لمحتوى غير قانوني", "spam"),
            ViolationNode("spam_promo_other", "الترويج لمحتوى آخر", "spam")
        )
    ),
    ViolationNode(
        id = "other",
        label = "أخرى",
        telegramReason = "other",
        children = listOf(
            ViolationNode("other_dislike", "لم يعجبني", "other"),
            ViolationNode("other_misinfo", "معلومات مزيفة أو تشهير", "other"),
            ViolationNode("other_adult", "محتوى للكبار غير قانوني", "other"),
            ViolationNode("other_illegal", "سلع وخدمات غير قانونية", "other"),
            ViolationNode("other_something_else", "شيء آخر", "other", askReason = false)
        )
    ),
    ViolationNode(
        id = "not_violation",
        label = "ليس مخالفاً، ولكن يجب إزالته",
        telegramReason = "other",
        askReason = false
    )
)
