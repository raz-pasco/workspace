package com.example.mvrclient

import com.google.gson.annotations.SerializedName

data class LoginRequest(
    val username: String,
    val password: String
)

data class TokenResponse(
    val access: String,
    val refresh: String
)

data class MealResponse(
    val id: Int,
    val user: Int,
    @SerializedName("meal_type") val mealType: String,
    @SerializedName("eaten_at") val eatenAt: String,
    val photo: String?
)
