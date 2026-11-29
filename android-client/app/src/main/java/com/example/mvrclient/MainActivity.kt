package com.example.mvrclient

import android.net.Uri
import android.os.Bundle
import android.view.LayoutInflater
import android.view.View
import android.view.ViewGroup
import android.widget.EditText
import android.widget.ImageView
import android.widget.TextView
import androidx.activity.result.contract.ActivityResultContracts
import androidx.appcompat.app.AlertDialog
import androidx.appcompat.app.AppCompatActivity
import androidx.lifecycle.lifecycleScope
import androidx.recyclerview.widget.LinearLayoutManager
import androidx.recyclerview.widget.RecyclerView
import com.bumptech.glide.Glide
import com.example.mvrclient.databinding.ActivityMainBinding
import com.example.mvrclient.databinding.DialogAddMealBinding
import com.example.mvrclient.databinding.ItemMealBinding
import kotlinx.coroutines.launch
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.MediaType.Companion.toMediaTypeOrNull
import okhttp3.MultipartBody
import okhttp3.RequestBody.Companion.asRequestBody
import okhttp3.RequestBody.Companion.toRequestBody
import retrofit2.HttpException
import java.io.File
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

class MainActivity : AppCompatActivity() {
    private lateinit var binding: ActivityMainBinding
    private val prefs by lazy { getSharedPreferences("mvr_session", MODE_PRIVATE) }

    private var accessToken: String?
        get() = prefs.getString("access_token", null)
        set(value) = prefs.edit().putString("access_token", value).apply()

    private var selectedPhotoUri: Uri? = null
    private var dialogPhotoName: TextView? = null

    private val photoPicker = registerForActivityResult(ActivityResultContracts.GetContent()) { uri ->
        if (uri != null) {
            selectedPhotoUri = uri
            dialogPhotoName?.text = "Photo selected"
        }
    }

    private val adapter = MealAdapter()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        binding = ActivityMainBinding.inflate(layoutInflater)
        setContentView(binding.root)

        binding.mealsRecycler.layoutManager = LinearLayoutManager(this)
        binding.mealsRecycler.adapter = adapter

        binding.loginButton.setOnClickListener { login() }
        binding.logoutButton.setOnClickListener { logout() }
        binding.addButton.setOnClickListener { showCreateMealDialog() }

        accessToken?.let {
            showMealsView()
            loadMeals()
        } ?: showLoginView()
    }

    private fun login() {
        val username = binding.usernameInput.text.toString().trim()
        val password = binding.passwordInput.text.toString()
        if (username.isEmpty() || password.isEmpty()) {
            binding.loginStatus.text = "Enter a username and password."
            return
        }

        binding.loginStatus.text = "Signing in..."
        lifecycleScope.launch {
            try {
                val token = ApiClient.api.login(LoginRequest(username, password))
                accessToken = token.access
                binding.loginStatus.text = ""
                showMealsView()
                loadMeals()
            } catch (error: HttpException) {
                binding.loginStatus.text = "Login failed (${error.code()})."
            } catch (error: Exception) {
                binding.loginStatus.text = "Cannot reach the server: ${error.message}"
            }
        }
    }

    private fun loadMeals() {
        val token = accessToken ?: return
        binding.mealsStatus.text = "Loading..."

        lifecycleScope.launch {
            try {
                val meals = ApiClient.api.meals("Bearer $token")
                adapter.submit(meals)
                binding.mealsStatus.text = if (meals.isEmpty()) "No meals recorded yet." else ""
            } catch (error: HttpException) {
                binding.mealsStatus.text = "Request failed (${error.code()})."
                if (error.code() == 401) logout()
            } catch (error: Exception) {
                binding.mealsStatus.text = "Cannot reach the server: ${error.message}"
            }
        }
    }

    private fun showCreateMealDialog() {
        selectedPhotoUri = null
        val dialogBinding = DialogAddMealBinding.inflate(layoutInflater)
        dialogPhotoName = dialogBinding.dialogPhotoName
        val defaultTime = SimpleDateFormat("yyyy-MM-dd'T'HH:mm:ssXXX", Locale.US).format(Date())
        dialogBinding.dialogMealTime.setText(defaultTime)

        dialogBinding.dialogChoosePhoto.setOnClickListener {
            photoPicker.launch("image/*")
        }

        val dialog = AlertDialog.Builder(this)
            .setTitle("Add meal")
            .setView(dialogBinding.root)
            .setNegativeButton("Cancel", null)
            .setPositiveButton("Save", null)
            .create()

        dialog.setOnShowListener {
            dialog.getButton(AlertDialog.BUTTON_POSITIVE).setOnClickListener {
                val mealType = dialogBinding.dialogMealType.text.toString().trim()
                val eatenAt = dialogBinding.dialogMealTime.text.toString().trim()
                val photoUri = selectedPhotoUri

                if (mealType.isEmpty() || eatenAt.isEmpty() || photoUri == null) {
                    dialogBinding.dialogPhotoName.text = "Meal type, time, and photo are required."
                    return@setOnClickListener
                }

                createMeal(mealType, eatenAt, photoUri)
                dialog.dismiss()
            }
        }

        dialog.show()
    }

    private fun createMeal(mealType: String, eatenAt: String, photoUri: Uri) {
        val token = accessToken ?: return
        lifecycleScope.launch {
            try {
                val mimeType = contentResolver.getType(photoUri) ?: "image/jpeg"
                val photoFile = copyPhotoToCache(photoUri)
                val photoPart = MultipartBody.Part.createFormData(
                    "photo",
                    photoFile.name,
                    photoFile.asRequestBody(mimeType.toMediaTypeOrNull())
                )

                ApiClient.api.createMeal(
                    authorization = "Bearer $token",
                    mealType = mealType.toRequestBody("text/plain".toMediaType()),
                    eatenAt = eatenAt.toRequestBody("text/plain".toMediaType()),
                    photo = photoPart
                )
                binding.mealsStatus.text = "Meal added."
                photoFile.delete()
                loadMeals()
            } catch (error: HttpException) {
                binding.mealsStatus.text = "Could not add meal (${error.code()})."
            } catch (error: Exception) {
                binding.mealsStatus.text = "Could not add meal: ${error.message}"
            }
        }
    }

    private fun copyPhotoToCache(uri: Uri): File {
        val file = File(cacheDir, "meal_${System.currentTimeMillis()}.jpg")
        contentResolver.openInputStream(uri)?.use { input ->
            file.outputStream().use { output -> input.copyTo(output) }
        } ?: throw IllegalArgumentException("Could not read selected photo")
        return file
    }

    private fun showLoginView() {
        binding.loginView.visibility = View.VISIBLE
        binding.mealsView.visibility = View.GONE
    }

    private fun showMealsView() {
        binding.loginView.visibility = View.GONE
        binding.mealsView.visibility = View.VISIBLE
    }

    private fun logout() {
        accessToken = null
        adapter.submit(emptyList())
        binding.passwordInput.text.clear()
        showLoginView()
    }
}

private class MealAdapter : RecyclerView.Adapter<MealAdapter.ViewHolder>() {
    private var meals = emptyList<MealResponse>()

    fun submit(items: List<MealResponse>) {
        meals = items
        notifyDataSetChanged()
    }

    override fun onCreateViewHolder(parent: ViewGroup, viewType: Int): ViewHolder {
        val binding = ItemMealBinding.inflate(LayoutInflater.from(parent.context), parent, false)
        return ViewHolder(binding)
    }

    override fun getItemCount(): Int = meals.size

    override fun onBindViewHolder(holder: ViewHolder, position: Int) {
        holder.bind(meals[position])
    }

    private class ViewHolder(private val binding: ItemMealBinding) : RecyclerView.ViewHolder(binding.root) {
        fun bind(meal: MealResponse) {
            binding.mealType.text = meal.mealType
            binding.mealTime.text = meal.eatenAt

            val photo = meal.photo
            if (photo.isNullOrBlank()) {
                binding.mealPhoto.visibility = View.GONE
            } else {
                binding.mealPhoto.visibility = View.VISIBLE
                val url = if (photo.startsWith("http")) photo else
                    BuildConfig.API_BASE_URL.trimEnd('/') + photo
                Glide.with(binding.root).load(url).centerCrop().into(binding.mealPhoto)
            }
        }
    }
}
