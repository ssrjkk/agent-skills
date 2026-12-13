using Unity.Entities;
using Unity.Mathematics;
using Unity.Transforms;
using UnityEngine;

namespace SkillExamples.GardenDrift
{
    public struct DriftRate : IComponentData
    {
        public float MetresPerSecond;
    }

    public partial struct DriftSystem : ISystem
    {
        public void OnCreate(ref SystemState state)
        {
            state.RequireForUpdate<DriftRate>();
        }

        public void OnUpdate(ref SystemState state)
        {
            float dt = SystemAPI.Time.DeltaTime;
            foreach (var (transform, rate) in SystemAPI.Query<RefRW<LocalTransform>, RefRO<DriftRate>>())
            {
                float3 pos = transform.ValueRO.Position;
                pos.x += rate.ValueRO.MetresPerSecond * dt;
                transform.ValueRW.Position = pos;
            }
        }
    }

    // Attach to an empty GameObject inside a SubScene to bake an entity.
    public sealed class DriftExercise : MonoBehaviour
    {
        public float metresPerSecond = 2f;

        public sealed class DriftBaker : Baker<DriftExercise>
        {
            public override void Bake(DriftExercise authoring)
            {
                Entity entity = GetEntity(TransformUsageFlags.Dynamic);
                AddComponent(entity, new DriftRate { MetresPerSecond = authoring.metresPerSecond });
            }
        }
    }
}
