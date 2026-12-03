package com.jillesvangurp.koiso.language

import io.kotest.matchers.nulls.shouldNotBeNull
import io.kotest.matchers.shouldBe
import kotlin.test.Test

class LanguageTest {
    @Test
    fun shouldLookUpLanguageCaseInsensitive() {
        val lang = Language.resolve("dEu")
        lang.shouldNotBeNull()
        lang.name shouldBe "German"
    }

    @Test
    fun shouldResolveCurrentLanguageAssignments() {
        Language.resolve("fjs")?.name shouldBe "Fiji Sign Language"
        Language.resolve("xiw")?.name shouldBe "Shiwa"
        Language.resolve("lui")?.name shouldBe "Luiseño"
        Language.resolve("cnr")?.source shouldBe LanguageSource.ISO_639_2
        Language.resolve("new")?.english shouldBe listOf("Nepal Bhasa", "Newar", "Newari")
        Language.resolve("asw")?.name shouldBe "Australian Indigenous Sign Languages"
    }

    @Test
    fun shouldContinueToResolveLegacyCodes() {
        Language.resolve("bh")?.code shouldBe "bh"
        Language.resolve("bih")?.code shouldBe "bih"
        Language.resolve("yol")?.name shouldBe "Yola"
        Language.resolve("ajp")?.name shouldBe "South Levantine Arabic"
        Language.resolve("apc")?.name shouldBe "Levantine Arabic"
    }

    @Test
    fun shouldFindLanguages() {
        val languages = Language.search("deutsch", fuzzy = true)
        println(languages.joinToString(",") { l -> "${l.code} (${l.name})" })

        languages.first().code shouldBe "de"
    }
}
