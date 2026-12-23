package com.shad.atyaf

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import com.shad.atyaf.ui.AppRoot
import com.shad.atyaf.ui.AtyafTheme

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            AtyafTheme {
                AppRoot()
            }
        }
    }
}
