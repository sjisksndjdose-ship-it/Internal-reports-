package com.shad.atyaf.ui

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.shad.atyaf.data.*
import com.shad.atyaf.telegram.TelegramBridge
import kotlinx.coroutines.launch
import java.util.UUID

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun SendScreen() {
    val ctx = androidx.compose.ui.platform.LocalContext.current
    val scope = rememberCoroutineScope()

    var linksText by remember { mutableStateOf("") }
    var countText by remember { mutableStateOf("1") }
    var delayText by remember { mutableStateOf("5") }
    var template by remember { mutableStateOf("") }
    var reason by remember { mutableStateOf("") }
    var pickedViolation by remember { mutableStateOf<ViolationNode?>(null) }
    var showPicker by remember { mutableStateOf(false) }

    var sending by remember { mutableStateOf(false) }
    var progress by remember { mutableStateOf("") }

    val accounts = remember { AccountStore.list() }
    var selectedAccount by remember { mutableStateOf(accounts.firstOrNull()) }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .verticalScroll(rememberScrollState())
            .padding(16.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp)
    ) {
        Text("الإرسال", style = MaterialTheme.typography.headlineMedium)

        // اختيار الحساب
        if (accounts.isEmpty()) {
            Card(colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.errorContainer)) {
                Text(
                    "أضف حساباً من الإعدادات أولاً",
                    modifier = Modifier.padding(12.dp),
                    color = MaterialTheme.colorScheme.onErrorContainer
                )
            }
        } else {
            var expanded by remember { mutableStateOf(false) }
            ExposedDropdownMenuBox(expanded = expanded, onExpandedChange = { expanded = !expanded }) {
                OutlinedTextField(
                    value = selectedAccount?.phone ?: "",
                    onValueChange = {},
                    readOnly = true,
                    label = { Text("الحساب") },
                    trailingIcon = { ExposedDropdownMenuDefaults.TrailingIcon(expanded) },
                    modifier = Modifier.menuAnchor().fillMaxWidth()
                )
                ExposedDropdownMenu(expanded = expanded, onDismissRequest = { expanded = false }) {
                    accounts.forEach { acc ->
                        DropdownMenuItem(
                            text = { Text(acc.phone) },
                            onClick = { selectedAccount = acc; expanded = false }
                        )
                    }
                }
            }
        }

        // الروابط
        OutlinedTextField(
            value = linksText,
            onValueChange = { linksText = it },
            label = { Text("الروابط (رابط في كل سطر)") },
            placeholder = { Text("https://t.me/username/123") },
            modifier = Modifier.fillMaxWidth().heightIn(min = 120.dp),
            maxLines = 8
        )

        // عدد الشد
        OutlinedTextField(
            value = countText,
            onValueChange = { countText = it.filter { c -> c.isDigit() } },
            label = { Text("عدد الشد (عدد البلاغات لكل رابط)") },
            keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number),
            modifier = Modifier.fillMaxWidth()
        )

        // التأخير
        OutlinedTextField(
            value = delayText,
            onValueChange = { delayText = it.filter { c -> c.isDigit() } },
            label = { Text("التأخير (ثانية، أدنى 5)") },
            keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number),
            modifier = Modifier.fillMaxWidth()
        )

        // نوع المخالفة
        OutlinedTextField(
            value = pickedViolation?.label ?: "",
            onValueChange = {},
            readOnly = true,
            label = { Text("نوع المخالفة") },
            modifier = Modifier.fillMaxWidth(),
            enabled = false
        )
        Button(
            onClick = { showPicker = true },
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(12.dp)
        ) { Text("اختر نوع المخالفة") }

        // السبب
        if (pickedViolation?.askReason == true) {
            OutlinedTextField(
                value = reason,
                onValueChange = { reason = it },
                label = { Text("السبب / رسالة البلاغ (اختياري)") },
                modifier = Modifier.fillMaxWidth(),
                maxLines = 4
            )
        }

        // الكليشة
        OutlinedTextField(
            value = template,
            onValueChange = { template = it },
            label = { Text("الكليشة (رسالة تنرسل وية البلاغ)") },
            modifier = Modifier.fillMaxWidth(),
            maxLines = 4
        )

        // زر الإرسال
        val canSend = !sending && selectedAccount != null && pickedViolation != null
                && linksText.isNotBlank() && (countText.toIntOrNull() ?: 0) > 0

        Button(
            onClick = {
                val acc = selectedAccount ?: return@Button
                val violation = pickedViolation ?: return@Button
                val apiId = SettingsStore.apiId
                val apiHash = SettingsStore.apiHash
                val links = linksText.lines().map { it.trim() }.filter { it.isNotEmpty() }
                val count = countText.toIntOrNull() ?: 1
                val delaySec = (delayText.toIntOrNull() ?: 5).coerceAtLeast(5)
                val sessionPath = acc.sessionPath

                sending = true
                scope.launch {
                    var success = 0
                    var failed = 0
                    val total = links.size * count
                    var processed = 0

                    outer@ for (link in links) {
                        for (i in 1..count) {
                            if (!sending) break@outer
                            val fullMsg = buildString {
                                if (reason.isNotBlank()) append(reason)
                                if (template.isNotBlank()) {
                                    if (isNotEmpty()) append("\n")
                                    append(template)
                                }
                            }
                            val res = TelegramBridge.report(
                                link = link,
                                reason = violation.telegramReason,
                                message = fullMsg,
                                sessionPath = sessionPath,
                                apiId = apiId,
                                apiHash = apiHash
                            )
                            processed++
                            progress = "قيد الإرسال: $processed / $total"

                            val log = ReportLog(
                                id = UUID.randomUUID().toString(),
                                timestamp = System.currentTimeMillis(),
                                link = link,
                                violationLabel = violation.label,
                                reason = reason,
                                template = template,
                                status = if (res.status == "ok") "success" else "failed",
                                error = res.error ?: ""
                            )
                            LogStore.add(log)

                            if (res.status == "ok") success++ else failed++

                            if (processed < total) {
                                kotlinx.coroutines.delay(delaySec * 1000L)
                            }
                        }
                    }

                    progress = "تم — نجح: $success | فشل: $failed"
                    sending = false
                }
            },
            enabled = canSend,
            modifier = Modifier.fillMaxWidth().height(56.dp),
            shape = RoundedCornerShape(16.dp)
        ) {
            Text(if (sending) "جاري الإرسال..." else "إرسال البلاغات", fontSize = 16.sp)
        }

        if (progress.isNotEmpty()) {
            Card {
                Text(progress, modifier = Modifier.padding(12.dp))
            }
        }

        if (showPicker) {
            ViolationPickerDialog(
                onDismiss = { showPicker = false },
                onPick = { pickedViolation = it }
            )
        }
    }
}
