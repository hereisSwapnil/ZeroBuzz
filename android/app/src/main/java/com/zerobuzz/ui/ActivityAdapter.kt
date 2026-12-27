package com.zerobuzz.ui

import android.graphics.Color
import android.graphics.drawable.Drawable
import android.text.format.DateUtils
import android.view.LayoutInflater
import android.view.ViewGroup
import android.view.animation.AccelerateDecelerateInterpolator
import androidx.recyclerview.widget.DiffUtil
import androidx.recyclerview.widget.ListAdapter
import androidx.recyclerview.widget.RecyclerView
import com.zerobuzz.R
import com.zerobuzz.data.NotificationRecord
import com.zerobuzz.databinding.ItemActivityGroupBinding
import com.zerobuzz.databinding.ItemNotificationBinding

sealed class ActivityListItem {
    data class GroupHeader(
        val packageName: String,
        val appName: String,
        val totalCount: Int,
        val blockedCount: Int,
        val latestTimestamp: Long,
        val isExpanded: Boolean
    ) : ActivityListItem()

    data class NotificationItem(
        val record: NotificationRecord
    ) : ActivityListItem()
}

class ActivityAdapter(
    private val onTogglePreference: (NotificationRecord) -> Unit
) : ListAdapter<ActivityListItem, RecyclerView.ViewHolder>(DiffCallback) {

    private var currentFilter: FilterMode = FilterMode.ALL
    private var rawList: List<NotificationRecord> = emptyList()
    private val expandedPackages = mutableSetOf<String>()
    private val iconCache = mutableMapOf<String, Drawable?>()
    private val arrowInterpolator = AccelerateDecelerateInterpolator()

    enum class FilterMode { ALL, UNBUZZ, BUZZ }

    fun updateData(list: List<NotificationRecord>) {
        rawList = list
        rebuildDisplayedList()
    }

    fun applyFilter(mode: FilterMode) {
        currentFilter = mode
        rebuildDisplayedList()
    }

    private fun toggleGroup(packageName: String) {
        if (!expandedPackages.add(packageName)) {
            expandedPackages.remove(packageName)
        }
        rebuildDisplayedList()
    }

    private fun rebuildDisplayedList() {
        val filtered = when (currentFilter) {
            FilterMode.ALL -> rawList
            FilterMode.UNBUZZ -> rawList.filter { it.isBlocked }
            FilterMode.BUZZ -> rawList.filter { !it.isBlocked }
        }

        val grouped = filtered
            .groupBy { it.packageName }
            .values
            .map { items ->
                val sortedItems = items.sortedByDescending { it.timestamp }
                val first = sortedItems.first()
                first to sortedItems
            }
            .sortedWith(
                compareByDescending<Pair<NotificationRecord, List<NotificationRecord>>> { it.first.timestamp }
                    .thenBy { it.first.appName.lowercase() }
            )

        val flatList = ArrayList<ActivityListItem>(filtered.size + grouped.size)
        for ((latest, items) in grouped) {
            val isExpanded = expandedPackages.contains(latest.packageName)
            flatList.add(
                ActivityListItem.GroupHeader(
                    packageName = latest.packageName,
                    appName = latest.appName,
                    totalCount = items.size,
                    blockedCount = items.count { it.isBlocked },
                    latestTimestamp = latest.timestamp,
                    isExpanded = isExpanded
                )
            )
            if (isExpanded) {
                for (record in items) {
                    flatList.add(ActivityListItem.NotificationItem(record))
                }
            }
        }
        submitList(flatList)
    }

    override fun getItemViewType(position: Int): Int {
        return when (getItem(position)) {
            is ActivityListItem.GroupHeader -> VIEW_TYPE_GROUP
            is ActivityListItem.NotificationItem -> VIEW_TYPE_NOTIFICATION
        }
    }

    override fun onCreateViewHolder(parent: ViewGroup, viewType: Int): RecyclerView.ViewHolder {
        val inflater = LayoutInflater.from(parent.context)
        return when (viewType) {
            VIEW_TYPE_GROUP -> {
                val binding = ItemActivityGroupBinding.inflate(inflater, parent, false)
                GroupViewHolder(binding)
            }
            else -> {
                val binding = ItemNotificationBinding.inflate(inflater, parent, false)
                NotificationViewHolder(binding)
            }
        }
    }

    override fun onBindViewHolder(holder: RecyclerView.ViewHolder, position: Int) {
        when (val item = getItem(position)) {
            is ActivityListItem.GroupHeader -> (holder as GroupViewHolder).bind(item, animateArrow = false)
            is ActivityListItem.NotificationItem -> (holder as NotificationViewHolder).bind(item.record)
        }
    }

    override fun onBindViewHolder(
        holder: RecyclerView.ViewHolder,
        position: Int,
        payloads: MutableList<Any>
    ) {
        if (payloads.contains(PAYLOAD_EXPAND_TOGGLE) && holder is GroupViewHolder) {
            val item = getItem(position) as? ActivityListItem.GroupHeader
            if (item != null) {
                holder.bind(item, animateArrow = true)
                return
            }
        }
        super.onBindViewHolder(holder, position, payloads)
    }

    private fun loadAppIcon(context: android.content.Context, packageName: String): Drawable? {
        return iconCache.getOrPut(packageName) {
            try {
                context.packageManager.getApplicationIcon(packageName)
            } catch (_: Exception) {
                null
            }
        }
    }

    inner class GroupViewHolder(
        private val binding: ItemActivityGroupBinding
    ) : RecyclerView.ViewHolder(binding.root) {

        fun bind(item: ActivityListItem.GroupHeader, animateArrow: Boolean) {
            binding.tvGroupAppName.text = item.appName

            val countText = if (item.totalCount == 1) "1 notification" else "${item.totalCount} notifications"
            val summary = if (item.blockedCount > 0) {
                "$countText · ${item.blockedCount} silenced"
            } else {
                val relativeTime = DateUtils.getRelativeTimeSpanString(
                    item.latestTimestamp,
                    System.currentTimeMillis(),
                    DateUtils.MINUTE_IN_MILLIS
                )
                "$countText · $relativeTime"
            }
            binding.tvGroupSummary.text = summary

            val icon = loadAppIcon(binding.root.context, item.packageName)
            if (icon != null) {
                binding.ivGroupAppIcon.setImageDrawable(icon)
            } else {
                binding.ivGroupAppIcon.setImageResource(R.drawable.ic_bell)
            }

            val targetRotation = if (item.isExpanded) 180f else 0f
            binding.ivExpandArrow.animate().cancel()
            if (animateArrow) {
                binding.ivExpandArrow.animate()
                    .rotation(targetRotation)
                    .setDuration(220L)
                    .setInterpolator(arrowInterpolator)
                    .start()
            } else {
                binding.ivExpandArrow.rotation = targetRotation
            }
            binding.ivExpandArrow.contentDescription = if (item.isExpanded) "Collapse" else "Expand"

            binding.root.setOnClickListener {
                toggleGroup(item.packageName)
            }
        }
    }

    inner class NotificationViewHolder(
        private val binding: ItemNotificationBinding
    ) : RecyclerView.ViewHolder(binding.root) {

        fun bind(record: NotificationRecord) {
            binding.tvTitle.text = record.title.ifBlank { "Notification" }
            binding.tvBody.text = record.text.ifBlank { "(No message body)" }

            val timeSpan = DateUtils.getRelativeTimeSpanString(
                record.timestamp,
                System.currentTimeMillis(),
                DateUtils.MINUTE_IN_MILLIS
            )
            binding.tvTime.text = timeSpan

            if (record.isBlocked) {
                binding.btnToggleSilence.setImageResource(R.drawable.ic_bell_off)
                binding.btnToggleSilence.setColorFilter(Color.parseColor("#7C3AED"))
                binding.btnToggleSilence.contentDescription = "Silenced (Tap to allow)"
            } else {
                binding.btnToggleSilence.setImageResource(R.drawable.ic_bell)
                binding.btnToggleSilence.setColorFilter(Color.parseColor("#06B6D4"))
                binding.btnToggleSilence.contentDescription = "Active (Tap to silence)"
            }

            binding.btnToggleSilence.setOnClickListener {
                onTogglePreference(record)
            }
        }
    }

    companion object {
        private const val VIEW_TYPE_GROUP = 0
        private const val VIEW_TYPE_NOTIFICATION = 1
        private const val PAYLOAD_EXPAND_TOGGLE = "expand_toggle"

        private val DiffCallback = object : DiffUtil.ItemCallback<ActivityListItem>() {
            override fun areItemsTheSame(oldItem: ActivityListItem, newItem: ActivityListItem): Boolean {
                return when {
                    oldItem is ActivityListItem.GroupHeader && newItem is ActivityListItem.GroupHeader ->
                        oldItem.packageName == newItem.packageName
                    oldItem is ActivityListItem.NotificationItem && newItem is ActivityListItem.NotificationItem ->
                        oldItem.record.id == newItem.record.id
                    else -> false
                }
            }

            override fun areContentsTheSame(oldItem: ActivityListItem, newItem: ActivityListItem): Boolean {
                return oldItem == newItem
            }

            override fun getChangePayload(oldItem: ActivityListItem, newItem: ActivityListItem): Any? {
                if (oldItem is ActivityListItem.GroupHeader &&
                    newItem is ActivityListItem.GroupHeader &&
                    oldItem.copy(isExpanded = newItem.isExpanded) == newItem &&
                    oldItem.isExpanded != newItem.isExpanded
                ) {
                    return PAYLOAD_EXPAND_TOGGLE
                }
                return null
            }
        }
    }
}
