package com.safeguard.smsbridge

import android.content.Intent
import android.os.Bundle
import android.util.Log
import android.widget.TextView
import androidx.appcompat.app.AppCompatActivity

class MainActivity : AppCompatActivity() {

    private lateinit var textView: TextView

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        textView = TextView(this)
        textView.textSize = 20f
        textView.setPadding(40, 60, 40, 40)

        setContentView(textView)

        processIntent(intent)
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)

        setIntent(intent)
        processIntent(intent)
    }

    private fun processIntent(intent: Intent?) {

        Log.d("SAFEGUARD_BRIDGE", "processIntent() called")

        if (intent == null) {
            textView.text = "SafeGuard SMS Bridge\n\nNO INTENT"
            return
        }

        val phone = intent.getStringExtra("phone_number")
        val message = intent.getStringExtra("message")

        Log.d("SAFEGUARD_BRIDGE", "phone = $phone")
        Log.d("SAFEGUARD_BRIDGE", "message = $message")

        textView.text =
            """
            SAFEGUARD SMS BRIDGE
            
            PHONE:
            ${phone ?: "NULL"}
            
            MESSAGE:
            ${message ?: "NULL"}
            
            INTENT ACTION:
            ${intent.action ?: "NULL"}
            
            INTENT DATA:
            ${intent.data ?: "NULL"}
            """.trimIndent()
    }
}