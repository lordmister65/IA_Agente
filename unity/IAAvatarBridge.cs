using System;
using System.Collections;
using UnityEngine;
using UnityEngine.Networking;

// Coloque em um GameObject da cena. Configure Animator com estados
// Idle, Listening, Thinking, Talking e Error; parâmetro string não é
// suportado no Animator, então use o int "AvatarState".
public class IAAvatarBridge : MonoBehaviour
{
    [Serializable]
    private class BridgeState
    {
        public string state;
        public string text;
        public double updated_at;
    }

    [SerializeField] private Animator animator;
    [SerializeField] private string endpoint = "http://127.0.0.1:8765/state";
    [SerializeField] private float pollingSeconds = 0.15f;
    private static readonly int AvatarState = Animator.StringToHash("AvatarState");

    private IEnumerator Start()
    {
        while (true)
        {
            using (var request = UnityWebRequest.Get(endpoint))
            {
                request.timeout = 2;
                yield return request.SendWebRequest();
                if (request.result == UnityWebRequest.Result.Success)
                {
                    var data = JsonUtility.FromJson<BridgeState>(request.downloadHandler.text);
                    if (data != null && animator != null)
                        animator.SetInteger(AvatarState, StateNumber(data.state));
                }
            }
            yield return new WaitForSeconds(pollingSeconds);
        }
    }

    private static int StateNumber(string state)
    {
        switch (state)
        {
            case "listening": return 1;
            case "thinking": return 2;
            case "talking": return 3;
            case "error": return 4;
            default: return 0;
        }
    }
}
