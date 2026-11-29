package com.example.mvrclient

import okhttp3.MultipartBody
import okhttp3.RequestBody
import retrofit2.http.Body
import retrofit2.http.GET
import retrofit2.http.Header
import retrofit2.http.Multipart
import retrofit2.http.POST
import retrofit2.http.Part

interface ApiService {
    @POST("api/token/")
    suspend fun login(@Body request: LoginRequest): TokenResponse

    @GET("meals/api/")
    suspend fun meals(@Header("Authorization") authorization: String): List<MealResponse>

    @Multipart
    @POST("meals/api/")
    suspend fun createMeal(
        @Header("Authorization") authorization: String,
        @Part("meal_type") mealType: RequestBody,
        @Part("eaten_at") eatenAt: RequestBody,
        @Part photo: MultipartBody.Part
    ): MealResponse
}
